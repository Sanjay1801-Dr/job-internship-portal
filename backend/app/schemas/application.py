from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, model_validator
from app.models.application import ApplicationStatus


class ApplicationBase(BaseModel):
    job_id: Optional[int] = None
    internship_id: Optional[int] = None
    resume_id: Optional[int] = None

    @model_validator(mode="after")
    def validate_single_target(self):
        has_job = self.job_id is not None
        has_internship = self.internship_id is not None
        if not (has_job ^ has_internship):
            raise ValueError("Application must target either a job or an internship, not both and not neither.")
        return self


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    status: Optional[ApplicationStatus] = None
    resume_id: Optional[int] = None


class ApplicationRead(ApplicationBase):
    id: int
    user_id: int
    status: ApplicationStatus
    applied_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
