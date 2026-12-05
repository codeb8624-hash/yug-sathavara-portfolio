"""Public inquiry intake and administrator inbox."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, inquiry_rate_limit, require_admin
from app.models import User
from app.schemas import (
    InquiryCreate,
    InquiryListResponse,
    InquiryRead,
    InquiryReceipt,
)
from app.services.inquiries import InquiryService

router = APIRouter(prefix="/inquiries", tags=["inquiries"])


@router.post(
    "",
    response_model=InquiryReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(inquiry_rate_limit)],
)
def create_inquiry(
    payload: InquiryCreate,
    db: Session = Depends(get_db),
) -> InquiryReceipt:
    inquiry = InquiryService(db).create(payload)
    return InquiryReceipt(id=inquiry.id, created_at=inquiry.created_at)


@router.get("", response_model=InquiryListResponse)
def list_inquiries(
    _: Annotated[User, Depends(require_admin)],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> InquiryListResponse:
    inquiries, total = InquiryService(db).list(limit=limit, offset=offset)
    return InquiryListResponse(
        items=[InquiryRead.model_validate(inquiry) for inquiry in inquiries],
        total=total,
    )
