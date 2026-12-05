"""Login, refresh-cookie rotation, and logout."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.deps import (
    enforce_login_email_limit,
    get_db,
    get_settings,
    login_rate_limit,
)
from app.core.config import Settings
from app.schemas import LoginRequest, TokenResponse, UserSummary
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE_PATH = "/api/v1/auth"


def _set_refresh_cookie(response: Response, settings: Settings, token: str) -> None:
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=token,
        max_age=settings.refresh_token_expire_days * 86_400,
        httponly=True,
        secure=settings.refresh_cookie_secure,
        samesite=settings.refresh_cookie_samesite,
        path=REFRESH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path=REFRESH_COOKIE_PATH,
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite=settings.refresh_cookie_samesite,
    )


def _refresh_unauthorized(settings: Settings) -> JSONResponse:
    response = JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": "Invalid or expired refresh token"},
        headers={"WWW-Authenticate": "Bearer"},
    )
    _clear_refresh_cookie(response, settings)
    return response


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(login_rate_limit)],
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenResponse:
    enforce_login_email_limit(request, settings, str(payload.email))
    service = AuthService(db, settings, request.app.state.dummy_password_hash)
    user = service.authenticate(
        str(payload.email),
        payload.password,
        request_id=getattr(request.state, "request_id", None),
    )
    access_token, expires_in, refresh_token = service.issue_tokens(user)
    _set_refresh_cookie(response, settings, refresh_token)
    return TokenResponse(
        access_token=access_token,
        expires_in=expires_in,
        user=UserSummary.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenResponse | JSONResponse:
    token = request.cookies.get(settings.refresh_cookie_name)
    if not token:
        return _refresh_unauthorized(settings)

    service = AuthService(db, settings, request.app.state.dummy_password_hash)
    try:
        user = service.user_from_refresh_token(token)
    except HTTPException:
        return _refresh_unauthorized(settings)

    access_token, expires_in, refresh_token = service.issue_tokens(user)
    _set_refresh_cookie(response, settings, refresh_token)
    return TokenResponse(
        access_token=access_token,
        expires_in=expires_in,
        user=UserSummary.model_validate(user),
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
) -> Response:
    _clear_refresh_cookie(response, settings)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
