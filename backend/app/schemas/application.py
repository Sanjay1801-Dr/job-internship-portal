from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.models.application import ApplicationStatus, VALID_STATUS_TRANSITIONS
from app.schemas.resume import ResumeSummary


class StatusHistoryItem(BaseModel):
    id: int
    application_id: int
    old_status: Optional[str] = None
    new_status: str
    changed_by: Optional[int] = Field(None, description="User ID who made the change")
    changed_by_id: Optional[int] = None
    changed_by_name: Optional[str] = None
    changed_by_role: Optional[str] = None
    changed_at: datetime
    comment: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ApplicationBase(BaseModel):
    job_id: Optional[int] = None
    internship_id: Optional[int] = None
    resume_id: Optional[int] = None
    cover_letter: Optional[str] = Field(None, max_length=10000, description="Optional applicant cover letter (max 10,000 characters)")

    @model_validator(mode="after")
    def validate_single_target(self):
        has_job = self.job_id is not None
        has_internship = self.internship_id is not None
        if not (has_job ^ has_internship):
            raise ValueError("Application must target either a job or an internship, not both and not neither.")
        return self


class ApplicationCreate(ApplicationBase):
    pass


class JobApplicationCreate(BaseModel):
    cover_letter: Optional[str] = Field(None, max_length=10000, description="Optional applicant cover letter (max 10,000 characters)")
    resume_id: Optional[int] = Field(None, description="Optional pre-existing resume reference")


class InternshipApplicationCreate(BaseModel):
    cover_letter: Optional[str] = Field(None, max_length=10000, description="Optional applicant cover letter (max 10,000 characters)")
    resume_id: Optional[int] = Field(None, description="Optional pre-existing resume reference")


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus = Field(..., description="Target status for the application")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional comment or notes for this status change (max 1,000 characters)")


class ApplicationWithdrawRequest(BaseModel):
    reason: Optional[str] = Field(None, max_length=1000, description="Optional candidate withdrawal reason (max 1,000 characters)")


class ApplicationUpdate(BaseModel):
    status: Optional[ApplicationStatus] = None
    resume_id: Optional[int] = None
    cover_letter: Optional[str] = Field(None, max_length=10000)


class ApplicantSummary(BaseModel):
    id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    profile_image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PostingSummary(BaseModel):
    id: int
    title: str
    company_id: int
    company_name: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None
    internship_type: Optional[str] = None
    application_type: str = Field(..., description="'JOB' or 'INTERNSHIP'")

    model_config = ConfigDict(from_attributes=True)


class ApplicationResponse(BaseModel):
    id: int
    user_id: int
    job_id: Optional[int] = None
    internship_id: Optional[int] = None
    resume_id: Optional[int] = None
    resume: Optional[ResumeSummary] = None
    resume_filename: Optional[str] = None
    resume_type: Optional[str] = None
    resume_size: Optional[int] = None
    status: ApplicationStatus
    cover_letter: Optional[str] = None
    applicant_name_snapshot: Optional[str] = None
    applicant_email_snapshot: Optional[str] = None
    applied_at: datetime
    created_at: datetime
    updated_at: datetime
    withdrawn_at: Optional[datetime] = None
    applicant: Optional[ApplicantSummary] = None
    posting: Optional[PostingSummary] = None
    latest_status_change: Optional[StatusHistoryItem] = None
    status_history: Optional[List[StatusHistoryItem]] = None

    model_config = ConfigDict(from_attributes=True)


class ApplicationListItem(BaseModel):
    id: int
    target_type: str = Field(..., description="'JOB' or 'INTERNSHIP'")
    posting_id: int
    posting_title: str
    company_id: int
    company_name: str
    applicant_name: str
    applicant_email: str
    status: ApplicationStatus
    applied_at: datetime
    created_at: datetime
    updated_at: datetime
    withdrawn_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ApplicationRead(ApplicationBase):
    id: int
    user_id: int
    status: ApplicationStatus
    applied_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
