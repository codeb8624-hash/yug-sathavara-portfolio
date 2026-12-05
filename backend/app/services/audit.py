"""Audit trail helper. Entries never include passwords, tokens, IPs, or user agents."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import AuditLog
from app.repositories import AuditRepository


class AuditService:
    def __init__(self, session: Session) -> None:
        self.repository = AuditRepository(session)

    def record(
        self,
        *,
        action: str,
        target_type: str,
        actor_user_id: int | None = None,
        target_id: str | None = None,
        details: dict | None = None,
        request_id: str | None = None,
    ) -> AuditLog:
        return self.repository.add(
            AuditLog(
                actor_user_id=actor_user_id,
                action=action,
                target_type=target_type,
                target_id=target_id,
                details=details or {},
                request_id=request_id,
            )
        )
