"""Authentication and token refresh rules."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import (
    TOKEN_TYPE_ACCESS,
    TOKEN_TYPE_REFRESH,
    TokenDecodeError,
    create_token,
    decode_token,
    verify_password,
)
from app.models import User
from app.repositories import UserRepository
from app.services.audit import AuditService


class AuthService:
    def __init__(self, session: Session, settings: Settings, dummy_hash: str) -> None:
        self.session = session
        self.settings = settings
        self.dummy_hash = dummy_hash
        self.users = UserRepository(session)
        self.audit = AuditService(session)

    def authenticate(
        self,
        email: str,
        password: str,
        *,
        request_id: str | None,
    ) -> User:
        user = self.users.get_by_email(email)
        encoded_hash = user.password_hash if user is not None else self.dummy_hash
        password_valid = verify_password(password, encoded_hash)

        if user is None or not password_valid or not user.is_active:
            self.audit.record(
                action="auth.login_failed",
                target_type="auth",
                target_id=str(user.id) if user is not None else None,
                actor_user_id=user.id if user is not None else None,
                details={"reason": "invalid_credentials"},
                request_id=request_id,
            )
            self.session.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user.last_login_at = datetime.now(timezone.utc)
        self.audit.record(
            action="auth.login",
            target_type="auth",
            target_id=str(user.id),
            actor_user_id=user.id,
            details={"role": user.role},
            request_id=request_id,
        )
        self.session.commit()
        self.session.refresh(user)
        return user

    def issue_tokens(self, user: User) -> tuple[str, int, str]:
        access_token, _ = create_token(
            user_id=user.id,
            role=user.role,
            token_type=TOKEN_TYPE_ACCESS,
            settings=self.settings,
        )
        refresh_token, _ = create_token(
            user_id=user.id,
            role=user.role,
            token_type=TOKEN_TYPE_REFRESH,
            settings=self.settings,
        )
        return (
            access_token,
            self.settings.access_token_expire_minutes * 60,
            refresh_token,
        )

    def user_from_refresh_token(self, token: str) -> User:
        try:
            payload = decode_token(
                token,
                settings=self.settings,
                expected_type=TOKEN_TYPE_REFRESH,
            )
        except TokenDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc

        user = self.users.get_by_id(int(payload["sub"]))
        if (
            user is None
            or not user.is_active
            or user.role != payload.get("role")
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
