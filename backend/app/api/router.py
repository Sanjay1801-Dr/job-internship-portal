from fastapi import APIRouter
from app.api.v1 import api_v1_router
from app.api.v1.health import router as health_router

api_router = APIRouter()

# Keep /api/health for Phase 1 frontend compatibility
api_router.include_router(health_router, tags=["Health"])

# Versioned /api/v1/ routes
api_router.include_router(api_v1_router, prefix="/v1")

__all__ = ["api_router"]
