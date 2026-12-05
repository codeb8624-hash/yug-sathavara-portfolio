"""Privacy-safe project view telemetry.

The raw client address and user-agent are only used as HMAC inputs. They are
never persisted or logged; only the 64-character digest is stored.
"""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import privacy_hash
from app.models import Project, ProjectView
from app.repositories import ProjectRepository, ViewRepository


class TelemetryService:
    def __init__(self, session: Session, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.projects = ProjectRepository(session)
        self.views = ViewRepository(session)

    def record_view(
        self,
        *,
        project_slug: str,
        client_host: str | None,
        user_agent: str | None,
    ) -> tuple[Project, bool]:
        project = self.projects.get_by_slug(project_slug)
        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        today = datetime.now(timezone.utc).date()
        source = "|".join(
            (
                str(project.id),
                today.isoformat(),
                client_host or "unknown",
                user_agent or "",
            )
        )
        visitor_hash = privacy_hash(self.settings.telemetry_key, source)

        if self.views.get(project.id, visitor_hash, today) is not None:
            return project, False

        counted = False
        try:
            self.views.add(
                ProjectView(
                    project_id=project.id,
                    visitor_hash=visitor_hash,
                    viewed_on=today,
                )
            )
            self.projects.increment_views(project.id)
            self.session.commit()
            counted = True
        except IntegrityError:
            # A concurrent request recorded the same daily visitor first.
            self.session.rollback()

        self.session.refresh(project)
        return project, counted
