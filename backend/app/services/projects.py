"""Project listing, public lookup, and admin CRUD rules."""

from __future__ import annotations

import re

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models import Project
from app.repositories import ProjectRepository
from app.schemas import (
    ProjectCategory,
    ProjectCreate,
    ProjectUpdate,
    ProjectVisibility,
)
from app.services.audit import AuditService


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug[:120] or "project"


def _storage_values(data: dict) -> dict:
    cleaned = dict(data)
    for key in ("category", "visibility"):
        if key in cleaned and cleaned[key] is not None:
            cleaned[key] = cleaned[key].value
    for key in ("repo_url", "demo_url"):
        if key in cleaned and cleaned[key] is not None:
            cleaned[key] = str(cleaned[key])
    return cleaned


class ProjectService:
    def __init__(self, session: Session, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.projects = ProjectRepository(session)
        self.audit = AuditService(session)

    def list(
        self,
        *,
        category: ProjectCategory | None = None,
        visibility: ProjectVisibility | None = None,
    ) -> tuple[list[Project], int]:
        projects = self.projects.list(category=category, visibility=visibility)
        return projects, len(projects)

    def get_by_slug(self, slug: str) -> Project:
        project = self.projects.get_by_slug(slug)
        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )
        return project

    def create(
        self,
        payload: ProjectCreate,
        *,
        actor_id: int,
        request_id: str | None,
    ) -> Project:
        data = _storage_values(payload.model_dump())
        data["slug"] = payload.slug or slugify(payload.title)
        if self.projects.get_by_slug(data["slug"]) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A project with that slug already exists",
            )

        project = Project(**data)
        try:
            self.projects.add(project)
            self.audit.record(
                action="project.create",
                target_type="project",
                target_id=str(project.id),
                actor_user_id=actor_id,
                details={
                    "slug": project.slug,
                    "visibility": project.visibility,
                },
                request_id=request_id,
            )
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A project with that slug already exists",
            ) from exc

        self.session.refresh(project)
        return project

    def update(
        self,
        project_id: int,
        payload: ProjectUpdate,
        *,
        actor_id: int,
        request_id: str | None,
    ) -> Project:
        project = self.projects.get_by_id(project_id)
        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        data = _storage_values(payload.model_dump(exclude_unset=True))
        if not data:
            return project

        new_slug = data.get("slug")
        if new_slug is not None and new_slug != project.slug:
            if self.projects.get_by_slug(new_slug) is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A project with that slug already exists",
                )

        for field_name, value in data.items():
            setattr(project, field_name, value)

        try:
            self.audit.record(
                action="project.update",
                target_type="project",
                target_id=str(project.id),
                actor_user_id=actor_id,
                details={"changed_fields": sorted(data)},
                request_id=request_id,
            )
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A project with that slug already exists",
            ) from exc

        self.session.refresh(project)
        return project

    def delete(
        self,
        project_id: int,
        *,
        actor_id: int,
        request_id: str | None,
    ) -> None:
        project = self.projects.get_by_id(project_id)
        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        slug = project.slug
        self.audit.record(
            action="project.delete",
            target_type="project",
            target_id=str(project.id),
            actor_user_id=actor_id,
            details={"slug": slug},
            request_id=request_id,
        )
        self.session.delete(project)
        self.session.commit()
