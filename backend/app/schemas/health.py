from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., description="Overall health status")
    service: str = Field(..., description="Name of the service")
    version: str = Field(..., description="Application version")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Current UTC timestamp"
    )
    environment: str = Field(..., description="Active runtime environment")
    database: Optional[str] = Field(
        default=None,
        description="Database connectivity status (connected/unavailable)"
    )


class ReadinessResponse(BaseModel):
    status: str = Field(..., description="Readiness status ('ready' or 'not_ready')")
    service: str = Field(..., description="Name of the service")
    version: str = Field(..., description="Application version")
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Current UTC timestamp"
    )
    database: str = Field(..., description="Database connectivity status")
    environment: str = Field(..., description="Active runtime environment")


class RootMessageResponse(BaseModel):
    message: str = Field(..., description="Welcome greeting message")

