from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.profile import router as profile_router
from app.api.v1.health import router as health_router
from app.api.v1.users import router as users_router
from app.api.v1.companies import router as companies_router
from app.api.v1.jobs import router as jobs_router
from app.api.v1.internships import router as internships_router
from app.api.v1.applications import router as applications_router
from app.api.v1.resumes import router as resumes_router
from app.api.v1.admin import router as admin_router
from app.api.v1.ai import router as ai_router
from app.api.v1.notifications import router as notifications_router

api_v1_router = APIRouter()

api_v1_router.include_router(health_router, tags=["Health"])
api_v1_router.include_router(auth_router)
api_v1_router.include_router(profile_router)
api_v1_router.include_router(users_router)
api_v1_router.include_router(companies_router)
api_v1_router.include_router(jobs_router)
api_v1_router.include_router(internships_router)
api_v1_router.include_router(applications_router)
api_v1_router.include_router(resumes_router)
api_v1_router.include_router(admin_router)
api_v1_router.include_router(ai_router)
api_v1_router.include_router(notifications_router)

__all__ = ["api_v1_router"]



