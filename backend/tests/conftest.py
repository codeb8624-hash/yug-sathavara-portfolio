from __future__ import annotations

import itertools
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Settings are validated at import time by app.main, so provide test-only
# environment values before importing the application factory.
os.environ.setdefault(
    "JWT_SECRET_KEY",
    "test-jwt-secret-0123456789-abcdefghijklmnopqrstuvwxyz-ABCDEF",
)
os.environ.setdefault(
    "TELEMETRY_HASH_KEY",
    "test-telemetry-secret-0123456789-abcdefghijklmnopqrstuvwxyz",
)
os.environ.setdefault("ADMIN_EMAIL", "admin@example.com")
os.environ.setdefault("ADMIN_PASSWORD", "CorrectHorseBatteryStaple123!")
os.environ.setdefault(
    "CORS_ORIGINS",
    '["http://testserver","http://localhost:3000"]',
)

from app.core.config import Settings  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models import User  # noqa: E402

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "CorrectHorseBatteryStaple123!"
JWT_SECRET = "test-jwt-secret-0123456789-abcdefghijklmnopqrstuvwxyz-ABCDEF"
TELEMETRY_SECRET = "test-telemetry-secret-0123456789-abcdefghijklmnopqrstuvwxyz"
REGULAR_EMAIL = "member@example.com"
REGULAR_PASSWORD = "MemberPassword123!"


def build_settings(tmp_path: Path, **overrides: object) -> Settings:
    values: dict[str, object] = {
        "environment": "test",
        "database_url": f"sqlite:///{(tmp_path / 'test-main.db').as_posix()}",
        "jwt_secret_key": JWT_SECRET,
        "telemetry_hash_key": TELEMETRY_SECRET,
        "admin_email": ADMIN_EMAIL,
        "admin_password": ADMIN_PASSWORD,
        "cors_origins": ["http://testserver", "http://localhost:3000"],
        "refresh_cookie_secure": False,
        "password_hash_iterations": 100_000,
        "login_rate_limit": 50,
        "inquiry_rate_limit": 50,
        "telemetry_rate_limit": 100,
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return build_settings(tmp_path)


@pytest.fixture
def settings_factory(tmp_path: Path):
    counter = itertools.count()

    def make(**overrides: object) -> Settings:
        overrides.setdefault(
            "database_url",
            f"sqlite:///{(tmp_path / f'test-{next(counter)}.db').as_posix()}",
        )
        return build_settings(tmp_path, **overrides)

    return make


@pytest.fixture
def app(settings: Settings):
    return create_app(settings)


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db(app, client):
    with app.state.db.session() as session:
        yield session


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def regular_user(app, client) -> dict[str, str]:
    with app.state.db.session() as session:
        session.add(
            User(
                email=REGULAR_EMAIL,
                password_hash=hash_password(REGULAR_PASSWORD, 100_000),
                role="user",
                is_active=True,
            )
        )
        session.commit()
    return {"email": REGULAR_EMAIL, "password": REGULAR_PASSWORD}
