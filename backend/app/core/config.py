"""Application configuration.

All secrets come from environment variables or `backend/.env`. Nothing in this
module contains a usable credential or signing key.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import EmailStr, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "Yug Sathavara Portfolio API"
    app_version: str = "1.0.0"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    database_url: str = "mysql+pymysql://root:@127.0.0.1:3307/portfolio_db"

    jwt_secret_key: SecretStr
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=15, ge=1, le=120)
    refresh_token_expire_days: int = Field(default=7, ge=1, le=30)
    refresh_cookie_name: str = "portfolio_refresh"
    refresh_cookie_secure: bool = False
    refresh_cookie_samesite: Literal["strict", "lax", "none"] = "strict"

    admin_email: EmailStr | None = None
    admin_password: SecretStr | None = None

    cors_origins: list[str] = [
        "http://127.0.0.1:8123",
        "http://localhost:8123",
    ]

    telemetry_hash_key: SecretStr | None = None

    login_rate_limit: int = Field(default=5, ge=1, le=100)
    login_rate_window_seconds: int = Field(default=60, ge=1, le=3600)
    inquiry_rate_limit: int = Field(default=5, ge=1, le=100)
    inquiry_rate_window_seconds: int = Field(default=600, ge=1, le=86400)
    telemetry_rate_limit: int = Field(default=60, ge=1, le=1000)
    telemetry_rate_window_seconds: int = Field(default=60, ge=1, le=3600)

    password_hash_iterations: int = Field(default=600_000, ge=100_000, le=2_000_000)

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        try:
            backend = make_url(value).get_backend_name()
        except Exception as exc:  # pragma: no cover - defensive
            raise ValueError("DATABASE_URL is not a valid SQLAlchemy URL") from exc
        if backend not in {"sqlite", "postgresql", "mysql"}:
            raise ValueError("DATABASE_URL must use sqlite, postgresql, or mysql")
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, values: list[str]) -> list[str]:
        cleaned: list[str] = []
        for raw in values:
            origin = raw.strip().rstrip("/")
            if not origin:
                continue
            if origin == "*":
                raise ValueError("Wildcard CORS origins are not permitted")
            parsed = urlsplit(origin)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError(f"Invalid CORS origin: {raw!r}")
            if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
                raise ValueError("CORS origins must not include a path, query, or fragment")
            cleaned.append(origin)
        if len(set(cleaned)) != len(cleaned):
            raise ValueError("Duplicate CORS origins are not permitted")
        return cleaned

    @model_validator(mode="after")
    def validate_security_settings(self) -> "Settings":
        jwt_secret = self.jwt_secret_key.get_secret_value()
        if len(jwt_secret) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")

        if self.telemetry_hash_key is not None:
            if len(self.telemetry_hash_key.get_secret_value()) < 32:
                raise ValueError("TELEMETRY_HASH_KEY must be at least 32 characters")

        if (self.admin_email is None) != (self.admin_password is None):
            raise ValueError("ADMIN_EMAIL and ADMIN_PASSWORD must be provided together")

        if self.admin_password is not None:
            password = self.admin_password.get_secret_value()
            if not 12 <= len(password) <= 256:
                raise ValueError("ADMIN_PASSWORD must be between 12 and 256 characters")

        if self.environment == "production":
            if self.debug:
                raise ValueError("DEBUG must be false in production")
            if not self.refresh_cookie_secure:
                raise ValueError("REFRESH_COOKIE_SECURE must be true in production")
            if not self.cors_origins:
                raise ValueError("At least one explicit CORS origin is required in production")
            if any(not origin.startswith("https://") for origin in self.cors_origins):
                raise ValueError("Production CORS origins must use HTTPS")

        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def telemetry_key(self) -> str:
        key = self.telemetry_hash_key or self.jwt_secret_key
        return key.get_secret_value()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
