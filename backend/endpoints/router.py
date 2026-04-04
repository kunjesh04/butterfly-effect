from fastapi import APIRouter

from backend.endpoints import health, ripple

api_router = APIRouter()
api_router.include_router(ripple.router, tags=["ripple"])
api_router.include_router(health.router, tags=["health"])
