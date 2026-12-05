from __future__ import annotations

import base64
import json
import time
from datetime import timedelta

import jwt as pyjwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import func, select

from app.core.security import create_token
from app.main import create_app
from app.models import AuditLog, Inquiry, User

VALID_INQUIRY = {
    "name": "Security Tester",
    "email": "security@example.com",
    "message": "This is a valid inquiry used by the adversarial security suite.",
}


def _login(client, email="admin@example.com", password="CorrectHorseBatteryStaple123!"):
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )


def _admin_headers(client):
    response = _login(client)
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _b64url(payload: dict) -> str:
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def test_security_headers_on_success_error_and_429(client):
    success = client.get("/api/v1/health")
    missing = client.get("/api/v1/projects/does-not-exist")
    bad_login = _login(client, password="WrongPassword123!")

    for response in (success, missing, bad_login):
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["x-frame-options"] == "DENY"
        assert response.headers["referrer-policy"] == "no-referrer"
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
        assert response.headers["cross-origin-opener-policy"] == "same-origin"
        assert response.headers["x-request-id"]

    assert success.headers["cache-control"] == "no-store"
    assert "strict-transport-security" not in success.headers


def test_allowed_cors_preflight_and_simple_request(client):
    preflight = client.options(
        "/api/v1/inquiries",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert preflight.status_code == 200
    assert (
        preflight.headers["access-control-allow-origin"]
        == "http://localhost:3000"
    )
    assert preflight.headers["access-control-allow-credentials"] == "true"

    simple = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:3000"},
    )
    assert simple.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "retry-after" in simple.headers["access-control-expose-headers"].lower()


def test_disallowed_cors_origin_gets_no_allow_origin_header(client):
    response = client.get(
        "/api/v1/health",
        headers={"Origin": "https://attacker.example"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_wildcard_cors_is_rejected_by_configuration(settings_factory):
    with pytest.raises(ValidationError):
        settings_factory(cors_origins=["*"])


def test_short_jwt_secret_is_rejected_by_configuration(settings_factory):
    with pytest.raises(ValidationError):
        settings_factory(jwt_secret_key="short")


def test_production_requires_secure_cookie_and_https_origins(settings_factory):
    with pytest.raises(ValidationError):
        settings_factory(
            environment="production",
            refresh_cookie_secure=False,
            cors_origins=["https://portfolio.example"],
        )

    with pytest.raises(ValidationError):
        settings_factory(
            environment="production",
            refresh_cookie_secure=True,
            cors_origins=["http://portfolio.example"],
        )


def test_production_sets_hsts_and_secure_cookie(settings_factory):
    settings = settings_factory(
        environment="production",
        refresh_cookie_secure=True,
        cors_origins=["https://portfolio.example"],
    )
    app = create_app(settings)
    with TestClient(app) as production_client:
        health = production_client.get("/api/v1/health")
        assert health.headers["strict-transport-security"].startswith("max-age=")

        login = _login(production_client)
        assert login.status_code == 200
        cookie = login.headers["set-cookie"].lower()
        assert "secure" in cookie
        assert "httponly" in cookie


def test_malformed_tampered_and_alg_none_tokens_are_rejected(client):
    malformed = client.get(
        "/api/v1/inquiries",
        headers={"Authorization": "Bearer not.a.token"},
    )
    assert malformed.status_code == 401

    token = _login(client).json()["access_token"]
    tampered = token[:-2] + ("aa" if token[-2:] != "aa" else "bb")
    assert (
        client.get(
            "/api/v1/inquiries",
            headers={"Authorization": f"Bearer {tampered}"},
        ).status_code
        == 401
    )

    now = int(time.time())
    unsigned = (
        f"{_b64url({'alg': 'none', 'typ': 'JWT'})}."
        f"{_b64url({'sub': '1', 'role': 'admin', 'type': 'access', 'iat': now, 'exp': now + 60, 'jti': 'x'})}."
    )
    assert (
        client.get(
            "/api/v1/inquiries",
            headers={"Authorization": f"Bearer {unsigned}"},
        ).status_code
        == 401
    )


def test_expired_access_and_refresh_tokens_are_rejected(client, app, db):
    admin = db.scalar(select(User).where(User.email == "admin@example.com"))
    expired_access, _ = create_token(
        user_id=admin.id,
        role=admin.role,
        token_type="access",
        settings=app.state.settings,
        expires_delta=timedelta(seconds=-60),
    )
    response = client.get(
        "/api/v1/inquiries",
        headers={"Authorization": f"Bearer {expired_access}"},
    )
    assert response.status_code == 401

    expired_refresh, _ = create_token(
        user_id=admin.id,
        role=admin.role,
        token_type="refresh",
        settings=app.state.settings,
        expires_delta=timedelta(seconds=-60),
    )
    client.cookies.set("portfolio_refresh", expired_refresh, path="/api/v1/auth")
    refreshed = client.post("/api/v1/auth/refresh")
    assert refreshed.status_code == 401


def test_token_role_must_match_database_role(client, app, db):
    admin = db.scalar(select(User).where(User.email == "admin@example.com"))
    stale_role_token, _ = create_token(
        user_id=admin.id,
        role="user",
        token_type="access",
        settings=app.state.settings,
    )

    response = client.get(
        "/api/v1/inquiries",
        headers={"Authorization": f"Bearer {stale_role_token}"},
    )

    assert response.status_code == 401


def test_login_rate_limit_blocks_brute_force_and_audits_attempts(settings_factory):
    app = create_app(
        settings_factory(
            login_rate_limit=3,
            login_rate_window_seconds=60,
        )
    )
    with TestClient(app) as limited:
        for _ in range(3):
            response = _login(limited, password="WrongPassword123!")
            assert response.status_code == 401

        blocked = _login(limited, password="WrongPassword123!")
        assert blocked.status_code == 429
        assert int(blocked.headers["retry-after"]) >= 1

        # Spoofing a forwarding header must not create a new limiter key.
        spoofed = limited.post(
            "/api/v1/auth/login",
            headers={"X-Forwarded-For": "203.0.113.10"},
            json={"email": "admin@example.com", "password": "WrongPassword123!"},
        )
        assert spoofed.status_code == 429

        with app.state.db.session() as session:
            failures = session.scalar(
                select(func.count())
                .select_from(AuditLog)
                .where(AuditLog.action == "auth.login_failed")
            )
            assert failures == 3

            keys = list(app.state.rate_limiter._events)
            assert keys
            assert all(len(key) == 64 for key in keys)
            assert not any("testclient" in key for key in keys)
            assert not any("admin@example.com" in key for key in keys)


def test_inquiry_rate_limit_blocks_spam(settings_factory):
    app = create_app(settings_factory(inquiry_rate_limit=2))
    with TestClient(app) as limited:
        for index in range(2):
            response = limited.post(
                "/api/v1/inquiries",
                json={**VALID_INQUIRY, "message": f"Valid spam test message number {index}."},
            )
            assert response.status_code == 201

        blocked = limited.post(
            "/api/v1/inquiries",
            json={**VALID_INQUIRY, "message": "This message should be rate limited."},
        )
        assert blocked.status_code == 429
        assert int(blocked.headers["retry-after"]) >= 1

        with app.state.db.session() as session:
            assert session.scalar(select(func.count()).select_from(Inquiry)) == 2


def test_xss_strings_stay_json_data(client):
    headers = _admin_headers(client)
    xss_title = "<script>alert('xss')</script>"
    created = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "title": xss_title,
            "summary": "Project used to verify that markup remains inert JSON data.",
            "description": "<img src=x onerror=alert(1)>",
            "category": "web",
            "visibility": "private",
            "stack": ["HTML"],
        },
    )

    assert created.status_code == 201
    assert created.headers["content-type"].startswith("application/json")
    assert created.headers["x-content-type-options"] == "nosniff"
    project = created.json()
    assert project["title"] == xss_title
    assert project["description"] == "<img src=x onerror=alert(1)>"

    public = client.get(f"/api/v1/projects/{project['slug']}")
    assert public.status_code == 200
    assert public.headers["content-type"].startswith("application/json")
    assert public.json()["title"] == xss_title

    inquiry = client.post(
        "/api/v1/inquiries",
        json={
            "name": "<img src=x onerror=alert(1)>",
            "email": "xss@example.com",
            "message": "<script>alert('stored')</script> remains text.",
        },
    )
    assert inquiry.status_code == 201
    admin_views = client.get("/api/v1/inquiries", headers=headers)
    assert admin_views.status_code == 200
    assert admin_views.headers["content-type"].startswith("application/json")
    assert admin_views.json()["items"][0]["message"] == (
        "<script>alert('stored')</script> remains text."
    )

    invalid = client.post("/api/v1/inquiries", json={**VALID_INQUIRY, "email": "bad"})
    assert invalid.status_code == 422
    assert invalid.headers["content-type"].startswith("application/json")
    assert "<html" not in invalid.text.lower()


def test_sql_injection_style_inputs_are_parameterized_or_rejected(client):
    enumeration = client.get(
        "/api/v1/projects",
        params={"category": "' OR 1=1 --"},
    )
    assert enumeration.status_code == 422

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "' OR 1=1 --"},
    )
    assert login.status_code == 401
    assert "access_token" not in login.json()

    headers = _admin_headers(client)
    payload = {
        "name": "SQLi Tester",
        "email": "sqli@example.com",
        "message": "'; DROP TABLE inquiries; -- this remains an inquiry message",
    }
    created = client.post("/api/v1/inquiries", json=payload)
    assert created.status_code == 201

    inbox = client.get("/api/v1/inquiries", headers=headers)
    assert inbox.status_code == 200
    assert inbox.json()["items"][0]["message"] == payload["message"]
    assert client.get("/api/v1/health").status_code == 200

    path_probe = client.get("/api/v1/projects/1%20OR%201%3D1")
    assert path_probe.status_code == 404


def test_public_payloads_reject_privilege_and_counter_mass_assignment(client):
    for extra in ({"is_admin": True}, {"role": "admin"}):
        inquiry = client.post(
            "/api/v1/inquiries",
            json={**VALID_INQUIRY, **extra},
        )
        assert inquiry.status_code == 422

        login = client.post(
            "/api/v1/auth/login",
            json={
                "email": "admin@example.com",
                "password": "CorrectHorseBatteryStaple123!",
                **extra,
            },
        )
        assert login.status_code == 422

    headers = _admin_headers(client)
    for extra in ({"is_admin": True}, {"role": "admin"}, {"view_count": 1000}):
        project = client.post(
            "/api/v1/projects",
            headers=headers,
            json={
                "title": f"Mass Assignment {sorted(extra)[0]}",
                "summary": "Project used to verify strict request schema validation.",
                "category": "web",
                **extra,
            },
        )
        assert project.status_code == 422

    view = client.post(
        "/api/v1/telemetry/view",
        json={"project_slug": "summra-ai", "visitor_hash": "attacker", "views": 999},
    )
    assert view.status_code == 422


def test_validation_errors_do_not_echo_passwords_or_markup(client):
    secret = "SuperSecretPassword123!<script>alert(1)</script>"
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "not-an-email", "password": secret},
    )

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/json")
    assert secret not in response.text
    assert "<script>" not in response.text
    assert "not-an-email" not in response.text

    inquiry = client.post(
        "/api/v1/inquiries",
        json={
            "name": "x<script>alert(1)</script>",
            "email": "bad",
            "message": "short",
        },
    )
    assert inquiry.status_code == 422
    assert "<script>" not in inquiry.text
    assert "bad" not in inquiry.text


def test_refresh_cookie_flags(client):
    response = _login(client)

    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert "path=/api/v1/auth" in cookie
    assert "max-age=" in cookie
