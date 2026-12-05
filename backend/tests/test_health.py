from __future__ import annotations

from sqlalchemy.exc import OperationalError

from app.api.deps import get_db


def test_health_reports_database_and_version(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "database": "ok",
        "version": "1.0.0",
        "environment": "test",
    }


def test_health_includes_security_headers(client):
    response = client.get("/api/v1/health")

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert response.headers["cache-control"] == "no-store"
    assert len(response.headers["x-request-id"]) == 32


def test_health_database_failure_is_generic_and_does_not_leak_details(client, app):
    class FailingSession:
        def execute(self, *_args, **_kwargs):
            raise OperationalError(
                "SELECT 1",
                {},
                Exception(
                    "Access denied for user 'root'@'127.0.0.1' "
                    "(using password: YES)"
                ),
            )

    app.dependency_overrides[get_db] = lambda: FailingSession()
    try:
        response = client.get("/api/v1/health")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}

    body = response.text.lower()
    assert "root" not in body
    assert "password" not in body
    assert "127.0.0.1" not in body
    assert "mysql" not in body
    assert "access denied" not in body
