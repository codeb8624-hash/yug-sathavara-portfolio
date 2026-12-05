"""FastAPI dependencies for database sessions, auth, RBAC, and rate limits."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.database import get_db
from app.core.security import TokenDecodeError, decode_token, privacy_hash
from app.models import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def _unauthorized(detail: str = "Authentication required") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()

    try:
        payload = decode_token(
            credentials.credentials,
            settings=settings,
            expected_type="access",
        )
    except TokenDecodeError as exc:
        raise _unauthorized("Invalid or expired access token") from exc

    user = db.get(User, int(payload["sub"]))
    if user is None or not user.is_active or user.role != payload.get("role"):
        raise _unauthorized("Invalid or expired access token")
    return user


def require_admin(
    user: Annotated[User, Depends(get_current_user)],
) -> User:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required",
        )
    return user


def _client_rate_key(request: Request, settings: Settings, scope: str) -> str:
    client_host = request.client.host if request.client else "unknown"
    return privacy_hash(settings.telemetry_key, f"{scope}|{client_host}")


def _enforce_limit(
    request: Request,
    settings: Settings,
    *,
    scope: str,
    limit: int,
    window_seconds: int,
) -> None:
    retry_after = request.app.state.rate_limiter.check(
        _client_rate_key(request, settings, scope),
        limit,
        window_seconds,
    )
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Try again later.",
            headers={"Retry-After": str(retry_after)},
        )


def login_rate_limit(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    _enforce_limit(
        request,
        settings,
        scope="login-ip",
        limit=settings.login_rate_limit,
        window_seconds=settings.login_rate_window_seconds,
    )


def enforce_login_email_limit(
    request: Request,
    settings: Settings,
    email: str,
) -> None:
    key = privacy_hash(
        settings.telemetry_key,
        f"login-email|{email.strip().lower()}",
    )
    retry_after = request.app.state.rate_limiter.check(
        key,
        settings.login_rate_limit,
        settings.login_rate_window_seconds,
    )
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Try again later.",
            headers={"Retry-After": str(retry_after)},
        )


def inquiry_rate_limit(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    _enforce_limit(
        request,
        settings,
        scope="inquiry-ip",
        limit=settings.inquiry_rate_limit,
        window_seconds=settings.inquiry_rate_window_seconds,
    )


def telemetry_rate_limit(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> None:
    _enforce_limit(
        request,
        settings,
        scope="telemetry-ip",
        limit=settings.telemetry_rate_limit,
        window_seconds=settings.telemetry_rate_window_seconds,
    )
