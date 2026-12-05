"""FastAPI application factory and ASGI entry point."""

from __future__ import annotations

import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import models as _models  # noqa: F401 - register ORM metadata
from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.database import Database
from app.core.middleware import SecurityHeadersMiddleware
from app.core.rate_limit import SlidingWindowRateLimiter
from app.core.security import hash_password
from app.services.seed import seed_all


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    database = Database(settings.database_url)

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        database.create_all()
        application.state.dummy_password_hash = hash_password(
            secrets.token_urlsafe(32),
            settings.password_hash_iterations,
        )
        try:
            with database.session() as session:
                seed_all(session, settings)
        except Exception:
            database.dispose()
            raise
        try:
            yield
        finally:
            database.dispose()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None if settings.is_production else "/redoc",
        openapi_url=None if settings.is_production else "/openapi.json",
        lifespan=lifespan,
    )

    app.state.settings = settings
    app.state.db = database
    app.state.rate_limiter = SlidingWindowRateLimiter()

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        # Do not echo submitted values: a malformed password or markup payload
        # must never be reflected in the response body.
        errors = [
            {
                "loc": error.get("loc", []),
                "msg": error.get("msg", "Invalid input"),
                "type": error.get("type", "value_error"),
            }
            for error in exc.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": errors})

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
        expose_headers=["X-Request-ID", "Retry-After"],
        max_age=600,
    )
    app.add_middleware(SecurityHeadersMiddleware, settings=settings)

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
