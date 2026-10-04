import enum
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.schemas.job import CompanySummaryNested, SortOrder


class InternshipTypeFilter(str, enum.Enum):
    SUMMER = "SUMMER"
    WINTER = "WINTER"
    FALL = "FALL"
    SPRING = "SPRING"
    CO_OP = "CO_OP"
    VIRTUAL = "VIRTUAL"
    YEAR_ROUND = "YEAR_ROUND"
    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    REMOTE = "REMOTE"
    HYBRID = "HYBRID"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            val_clean = value.strip().upper()
            for member in cls:
                if member.value == val_clean:
                    return member
        return None


class InternshipSortBy(str, enum.Enum):
    RELEVANCE = "relevance"
    NEWEST = "newest"
    OLDEST = "oldest"
    STIPEND = "stipend"
    TITLE = "title"
    COMPANY = "company"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            val_clean = value.strip().lower()
            for member in cls:
                if member.value == val_clean:
                    return member
        return None


class InternshipBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255, description="Cohort or role title")
    description: str = Field(..., min_length=10, description="Internship overview and curriculum")
    location: str = Field(..., max_length=255, description="Location or Remote")
    duration: str = Field(..., min_length=2, max_length=100, description="e.g. 12 Weeks, 3 Months, Summer 2026")
    stipend: Optional[str] = Field(None, max_length=100, description="Stipend rate or Unpaid/Paid descriptor")
    stipend_min: Optional[float] = Field(None, ge=0, description="Minimum stipend amount")
    stipend_max: Optional[float] = Field(None, ge=0, description="Maximum stipend amount")
    stipend_currency: str = Field(default="USD", max_length=10, description="Currency code (USD, INR, etc.)")
    skills: Optional[List[str]] = Field(None, description="Technologies or competencies developed")
    requirements: Optional[str] = Field(None, description="Eligibility requirements and prerequisites")
    responsibilities: Optional[str] = Field(None, description="Learning objectives and project duties")
    start_date: Optional[datetime] = Field(None, description="Cohort commencement date")
    application_deadline: Optional[datetime] = Field(None, description="Final application cutoff date")
    internship_type: str = Field(default="FULL_TIME", max_length=50, description="FULL_TIME, PART_TIME, REMOTE, HYBRID")
    is_active: bool = Field(default=True, description="Active status flag")
    is_published: bool = Field(default=True, description="Published status flag (false = draft)")

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 3:
            raise ValueError("Title must be at least 3 characters.")
        return stripped

    @field_validator("stipend")
    @classmethod
    def validate_stipend(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return None
        stripped = v.strip()
        # If numeric string with negative sign, reject
        try:
            val = float(stripped.replace("$", "").replace(",", "").replace("/hr", "").replace("/mo", "").strip())
            if val < 0:
                raise ValueError("Stipend cannot be a negative amount.")
        except (ValueError, TypeError):
            if stripped.startswith("-"):
                raise ValueError("Stipend cannot be a negative amount.")
        return stripped


class InternshipCreate(InternshipBase):
    company_id: Optional[int] = Field(
        None, description="Associated employer company ID (auto-derived for recruiters)"
    )


class InternshipUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    location: Optional[str] = Field(None, max_length=255)
    duration: Optional[str] = Field(None, min_length=2, max_length=100)
    stipend: Optional[str] = Field(None, max_length=100)
    stipend_min: Optional[float] = Field(None, ge=0)
    stipend_max: Optional[float] = Field(None, ge=0)
    stipend_currency: Optional[str] = Field(None, max_length=10)
    skills: Optional[List[str]] = None
    requirements: Optional[str] = None
    responsibilities: Optional[str] = None
    start_date: Optional[datetime] = None
    application_deadline: Optional[datetime] = None
    internship_type: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None
    is_published: Optional[bool] = None

    @field_validator("stipend")
    @classmethod
    def validate_stipend(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return None
        stripped = v.strip()
        try:
            val = float(stripped.replace("$", "").replace(",", "").replace("/hr", "").replace("/mo", "").strip())
            if val < 0:
                raise ValueError("Stipend cannot be a negative amount.")
        except (ValueError, TypeError):
            if stripped.startswith("-"):
                raise ValueError("Stipend cannot be a negative amount.")
        return stripped


class InternshipResponse(InternshipBase):
    id: int
    company_id: int
    company: Optional[CompanySummaryNested] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Backwards compatibility and role aliases
InternshipRead = InternshipResponse
InternshipPublicResponse = InternshipResponse
InternshipRecruiterResponse = InternshipResponse
