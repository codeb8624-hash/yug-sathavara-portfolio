"""Version 1 API router."""

from fastapi import APIRouter

from app.api.v1 import auth, health, inquiries, projects, telemetry

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(projects.router)
api_router.include_router(inquiries.router)
api_router.include_router(auth.router)
api_router.include_router(telemetry.router)
