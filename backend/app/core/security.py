"""Password hashing, JWT handling, and privacy-preserving hashes."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

import jwt
from jwt import InvalidTokenError

from app.core.config import Settings

PBKDF2_ALGORITHM = "pbkdf2_sha256"
MIN_ITERATIONS = 100_000
MAX_ITERATIONS = 2_000_000
TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"


class TokenDecodeError(Exception):
    """Raised when a JWT is missing required claims, expired, or invalid."""


def hash_password(password: str, iterations: int = 600_000) -> str:
    if not MIN_ITERATIONS <= iterations <= MAX_ITERATIONS:
        raise ValueError("Password hash iteration count is out of bounds")
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return "$".join(
        (
            PBKDF2_ALGORITHM,
            str(iterations),
            base64.b64encode(salt).decode("ascii"),
            base64.b64encode(digest).decode("ascii"),
        )
    )


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations_raw, salt_raw, digest_raw = encoded.split("$", 3)
        if algorithm != PBKDF2_ALGORITHM:
            return False
        iterations = int(iterations_raw)
        if not MIN_ITERATIONS <= iterations <= MAX_ITERATIONS:
            return False
        salt = base64.b64decode(salt_raw, validate=True)
        expected = base64.b64decode(digest_raw, validate=True)
    except (ValueError, TypeError):
        return False

    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_token(
    *,
    user_id: int,
    role: str,
    token_type: Literal["access", "refresh"],
    settings: Settings,
    expires_delta: timedelta | None = None,
) -> tuple[str, datetime]:
    now = _now()
    if expires_delta is None:
        expires_delta = (
            timedelta(minutes=settings.access_token_expire_minutes)
            if token_type == TOKEN_TYPE_ACCESS
            else timedelta(days=settings.refresh_token_expire_days)
        )
    expires_at = now + expires_delta
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
        "jti": secrets.token_urlsafe(16),
    }
    token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )
    return token, expires_at


def decode_token(
    token: str,
    *,
    settings: Settings,
    expected_type: Literal["access", "refresh"],
) -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            options={
                "require": ["exp", "iat", "sub", "type", "jti"],
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": True,
            },
        )
    except (InvalidTokenError, ValueError, TypeError) as exc:
        raise TokenDecodeError("Invalid or expired token") from exc

    if payload.get("type") != expected_type:
        raise TokenDecodeError("Incorrect token type")
    subject = payload.get("sub")
    if not isinstance(subject, str) or not subject.isdigit():
        raise TokenDecodeError("Invalid token subject")
    role = payload.get("role")
    if not isinstance(role, str) or not role:
        raise TokenDecodeError("Invalid token role")
    return payload


def privacy_hash(secret: str, value: str) -> str:
    """Return a keyed, one-way hash suitable for rate-limit and view keys."""
    return hmac.new(
        secret.encode("utf-8"),
        value.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
