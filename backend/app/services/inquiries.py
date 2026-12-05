"""Public inquiry intake and admin retrieval."""

from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Inquiry
from app.repositories import InquiryRepository, ProjectRepository
from app.schemas import InquiryCreate


class InquiryService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.inquiries = InquiryRepository(session)
        self.projects = ProjectRepository(session)

    def create(self, payload: InquiryCreate) -> Inquiry:
        project_id: int | None = None
        if payload.project_slug is not None:
            project = self.projects.get_by_slug(payload.project_slug)
            if project is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Project not found",
                )
            project_id = project.id

        inquiry = Inquiry(
            name=payload.name,
            email=str(payload.email).strip().lower(),
            company=payload.company,
            message=payload.message,
            project_id=project_id,
        )
        self.inquiries.add(inquiry)
        self.session.commit()
        self.session.refresh(inquiry)
        return inquiry

    def list(self, *, limit: int, offset: int) -> tuple[list[Inquiry], int]:
        return (
            self.inquiries.list(limit=limit, offset=offset),
            self.inquiries.count(),
        )
