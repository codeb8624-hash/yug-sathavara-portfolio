"""Project listing, detail, and admin CRUD endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_settings, require_admin
from app.core.config import Settings
from app.models import User
from app.schemas import (
    ProjectCategory,
    ProjectCreate,
    ProjectListResponse,
    ProjectRead,
    ProjectUpdate,
    ProjectVisibility,
)
from app.services.projects import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


def _service(db: Session, settings: Settings) -> ProjectService:
    return ProjectService(db, settings)


@router.get("", response_model=ProjectListResponse)
def list_projects(
    category: ProjectCategory | None = Query(default=None),
    visibility: ProjectVisibility | None = Query(default=None),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ProjectListResponse:
    projects, total = _service(db, settings).list(
        category=category,
        visibility=visibility,
    )
    return ProjectListResponse(
        items=[ProjectRead.model_validate(project) for project in projects],
        total=total,
    )


@router.get("/{slug}", response_model=ProjectRead)
def get_project(
    slug: str,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ProjectRead:
    project = _service(db, settings).get_by_slug(slug)
    return ProjectRead.model_validate(project)


@router.post(
    "",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    payload: ProjectCreate,
    request: Request,
    admin: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ProjectRead:
    project = _service(db, settings).create(
        payload,
        actor_id=admin.id,
        request_id=getattr(request.state, "request_id", None),
    )
    return ProjectRead.model_validate(project)


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    request: Request,
    admin: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ProjectRead:
    project = _service(db, settings).update(
        project_id,
        payload,
        actor_id=admin.id,
        request_id=getattr(request.state, "request_id", None),
    )
    return ProjectRead.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    request: Request,
    admin: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    _service(db, settings).delete(
        project_id,
        actor_id=admin.id,
        request_id=getattr(request.state, "request_id", None),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
