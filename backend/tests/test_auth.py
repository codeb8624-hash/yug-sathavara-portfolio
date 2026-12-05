from __future__ import annotations

import json

from sqlalchemy import select

from app.core.security import decode_token, hash_password
from app.models import AuditLog, User

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "CorrectHorseBatteryStaple123!"
REGULAR_EMAIL = "member@example.com"
REGULAR_PASSWORD = "MemberPassword123!"
VALID_PROJECT = {
    "title": "Admin Test Project",
    "summary": "A project created through the protected administrator endpoint.",
    "description": "Used to verify authenticated project administration.",
    "category": "web",
    "visibility": "public",
    "stack": ["FastAPI", "SQLAlchemy"],
}


def login(client, email: str = ADMIN_EMAIL, password: str = ADMIN_PASSWORD):
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )


def test_admin_login_issues_access_token_and_http_only_refresh_cookie(client, app):
    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 900
    assert body["user"]["email"] == ADMIN_EMAIL
    assert body["user"]["role"] == "admin"
    assert "password" not in json.dumps(body).lower()
    assert "refresh_token" not in body

    payload = decode_token(
        body["access_token"],
        settings=app.state.settings,
        expected_type="access",
    )
    assert payload["role"] == "admin"
    assert payload["sub"] == str(body["user"]["id"])

    cookie = response.headers["set-cookie"].lower()
    assert "portfolio_refresh=" in cookie
    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert "path=/api/v1/auth" in cookie


def test_bad_password_is_generic_and_audited(client, db):
    response = login(client, password="WrongPassword123!")

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert response.headers["www-authenticate"] == "Bearer"

    entries = db.scalars(
        select(AuditLog).where(AuditLog.action == "auth.login_failed")
    ).all()
    assert len(entries) == 1
    assert entries[0].details == {"reason": "invalid_credentials"}
    assert ADMIN_EMAIL not in json.dumps(entries[0].details)
    assert "WrongPassword123!" not in json.dumps(entries[0].details)


def test_unknown_email_is_generic_and_audited(client, db):
    response = login(client, email="nobody@example.com")

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"

    entry = db.scalar(
        select(AuditLog).where(AuditLog.action == "auth.login_failed")
    )
    assert entry is not None
    assert entry.actor_user_id is None
    assert "nobody@example.com" not in json.dumps(entry.details)


def test_inactive_user_cannot_log_in(app, client, db):
    with app.state.db.session() as session:
        session.add(
            User(
                email="inactive@example.com",
                password_hash=hash_password(
                    "InactivePassword123!",
                    100_000,
                ),
                role="admin",
                is_active=False,
            )
        )
        session.commit()

    response = login(client, email="inactive@example.com", password="InactivePassword123!")

    assert response.status_code == 401


def test_refresh_rotates_tokens(client):
    first = login(client)
    assert first.status_code == 200
    old_access = first.json()["access_token"]
    old_cookie = client.cookies.get("portfolio_refresh")

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"] != old_access
    assert body["user"]["role"] == "admin"
    new_cookie = client.cookies.get("portfolio_refresh")
    assert new_cookie and new_cookie != old_cookie
    assert "httponly" in response.headers["set-cookie"].lower()


def test_refresh_without_cookie_is_rejected(client):
    client.cookies.clear()

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired refresh token"


def test_refresh_with_invalid_cookie_is_rejected_and_cleared(client):
    client.cookies.set("portfolio_refresh", "not-a-real-token", path="/api/v1/auth")

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 401
    set_cookie = response.headers.get("set-cookie", "").lower()
    assert "portfolio_refresh=" in set_cookie
    assert "max-age=0" in set_cookie


def test_access_token_cannot_be_used_as_refresh_token(client):
    response = login(client)
    access_token = response.json()["access_token"]
    client.cookies.set("portfolio_refresh", access_token, path="/api/v1/auth")

    refreshed = client.post("/api/v1/auth/refresh")

    assert refreshed.status_code == 401


def test_refresh_token_cannot_be_used_as_access_token(client):
    login(client)
    refresh_token = client.cookies.get("portfolio_refresh")

    response = client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {refresh_token}"},
        json=VALID_PROJECT,
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_missing_token_is_401_for_admin_routes(client):
    project_response = client.post("/api/v1/projects", json=VALID_PROJECT)
    inquiry_response = client.get("/api/v1/inquiries")

    assert project_response.status_code == 401
    assert inquiry_response.status_code == 401


def test_non_admin_is_403_on_admin_routes(client, regular_user):
    response = login(client, email=REGULAR_EMAIL, password=REGULAR_PASSWORD)
    assert response.status_code == 200
    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json=VALID_PROJECT,
    )
    inquiry_response = client.get("/api/v1/inquiries", headers=headers)

    assert project_response.status_code == 403
    assert inquiry_response.status_code == 403


def test_malformed_access_token_is_401(client):
    response = client.post(
        "/api/v1/projects",
        headers={"Authorization": "Bearer definitely-not-a-jwt"},
        json=VALID_PROJECT,
    )

    assert response.status_code == 401


def test_tampered_access_token_is_401(client):
    token = login(client).json()["access_token"]
    tampered = token[:-2] + ("aa" if token[-2:] != "aa" else "bb")

    response = client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {tampered}"},
        json=VALID_PROJECT,
    )

    assert response.status_code == 401


def test_logout_clears_refresh_cookie(client):
    login(client)
    assert client.cookies.get("portfolio_refresh") is not None

    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert client.cookies.get("portfolio_refresh") is None
