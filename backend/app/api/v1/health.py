import logging
from typing import Optional
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.schemas.health import HealthResponse, ReadinessResponse

logger = logging.getLogger("app.health")
router = APIRouter()


def check_db_alive(db: Session) -> bool:
    """
    Safely ping the database session using a lightweight connection check.
    Returns True if database is responding, False otherwise.
    Never exposes connection credentials or internal system errors.
    """
    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        logger.debug("Database connectivity probe failed: %s", exc)
        return False


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness Health Check",
    description="Returns current service health, version, runtime environment, and safe database connectivity status."
)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """
    Liveness health check endpoint for monitoring uptime and service state.
    Reports service uptime, version, and database connectivity state safely without leaking secrets.
    """
    db_ok = check_db_alive(db)
    return HealthResponse(
        status="healthy",
        service=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        database="connected" if db_ok else "unavailable",
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness Probe",
    description="Verifies that critical dependencies (database) are available to serve incoming traffic."
)
def readiness_check(db: Session = Depends(get_db)):
    """
    Readiness probe for deployment orchestrators (Render, Railway, Kubernetes, Vercel).
    Returns HTTP 200 when ready to accept traffic, or HTTP 503 if dependencies are unavailable.
    """
    db_ok = check_db_alive(db)
    if not db_ok:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "service": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "database": "unavailable",
                "environment": settings.ENVIRONMENT,
            }
        )

    return ReadinessResponse(
        status="ready",
        service=settings.PROJECT_NAME,
        version=settings.VERSION,
        database="connected",
        environment=settings.ENVIRONMENT,
    )


