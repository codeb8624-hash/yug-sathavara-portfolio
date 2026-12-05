"""Privacy-safe project view telemetry endpoint."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_settings, telemetry_rate_limit
from app.core.config import Settings
from app.schemas import ViewEventCreate, ViewEventResponse
from app.services.telemetry import TelemetryService

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.post(
    "/view",
    response_model=ViewEventResponse,
    dependencies=[Depends(telemetry_rate_limit)],
)
def record_view(
    payload: ViewEventCreate,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> ViewEventResponse:
    service = TelemetryService(db, settings)
    project, counted = service.record_view(
        project_slug=payload.project_slug,
        client_host=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    return ViewEventResponse(
        project_slug=project.slug,
        counted=counted,
        views=project.view_count,
    )
