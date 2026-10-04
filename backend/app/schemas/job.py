import enum
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator


class EmploymentTypeFilter(str, enum.Enum):
    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    CONTRACT = "CONTRACT"
    INTERNSHIP = "INTERNSHIP"
    FREELANCE = "FREELANCE"
    REMOTE = "REMOTE"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            val_clean = value.strip().upper()
            for member in cls:
                if member.value == val_clean:
                    return member
        return None


class ExperienceLevelFilter(str, enum.Enum):
    ENTRY = "ENTRY"
    MID = "MID"
    SENIOR = "SENIOR"
    LEAD = "LEAD"
    EXECUTIVE = "EXECUTIVE"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            val_clean = value.strip().upper()
            for member in cls:
                if member.value == val_clean:
                    return member
        return None


class JobSortBy(str, enum.Enum):
    RELEVANCE = "relevance"
    NEWEST = "newest"
    OLDEST = "oldest"
    SALARY = "salary"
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


class SortOrder(str, enum.Enum):
    ASC = "asc"
    DESC = "desc"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            val_clean = value.strip().lower()
            for member in cls:
                if member.value == val_clean:
                    return member
        return None


class CompanySummaryNested(BaseModel):
    id: int
    name: str
    logo_url: Optional[str] = None
    location: Optional[str] = None
    industry: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class JobBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255, description="Job title / position name")
    description: str = Field(..., min_length=10, description="Comprehensive job description")
    location: str = Field(..., max_length=255, description="Work location or Remote")
    employment_type: str = Field(default="FULL_TIME", max_length=50, description="FULL_TIME, PART_TIME, CONTRACT, INTERNSHIP, FREELANCE")
    experience_level: str = Field(default="MID", max_length=50, description="ENTRY, MID, SENIOR, LEAD, EXECUTIVE")
    salary_min: Optional[float] = Field(None, ge=0, description="Minimum compensation range")
    salary_max: Optional[float] = Field(None, ge=0, description="Maximum compensation range")
    salary_currency: str = Field(default="USD", max_length=10, description="Currency code (USD, INR, EUR, etc.)")
    skills: Optional[List[str]] = Field(None, description="List of required or desired skills")
    benefits: Optional[List[str]] = Field(None, description="Perks and benefits offered")
    requirements: Optional[str] = Field(None, description="Role requirements and expectations")
    responsibilities: Optional[str] = Field(None, description="Key duties and day-to-day responsibilities")
    qualifications: Optional[str] = Field(None, description="Education and experience qualifications")
    application_deadline: Optional[datetime] = Field(None, description="Last date for candidate submissions")
    is_active: bool = Field(default=True, description="Active status flag")
    is_published: bool = Field(default=True, description="Published status flag (false = draft)")

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 3:
            raise ValueError("Title must be at least 3 characters.")
        return stripped

    @field_validator("salary_min", "salary_max")
    @classmethod
    def validate_salary_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("Salary value cannot be negative.")
        return v

    @model_validator(mode="after")
    def validate_salary_range(self) -> "JobBase":
        if self.salary_min is not None and self.salary_max is not None:
            if self.salary_max < self.salary_min:
                raise ValueError("salary_max cannot be less than salary_min.")
        return self


class JobCreate(JobBase):
    company_id: Optional[int] = Field(
        None, description="Associated employer company ID (auto-derived for recruiters)"
    )


class JobUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    location: Optional[str] = Field(None, max_length=255)
    employment_type: Optional[str] = Field(None, max_length=50)
    experience_level: Optional[str] = Field(None, max_length=50)
    salary_min: Optional[float] = Field(None, ge=0)
    salary_max: Optional[float] = Field(None, ge=0)
    salary_currency: Optional[str] = Field(None, max_length=10)
    skills: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    requirements: Optional[str] = None
    responsibilities: Optional[str] = None
    qualifications: Optional[str] = None
    application_deadline: Optional[datetime] = None
    is_active: Optional[bool] = None
    is_published: Optional[bool] = None

    @field_validator("salary_min", "salary_max")
    @classmethod
    def validate_salary_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("Salary value cannot be negative.")
        return v

    @model_validator(mode="after")
    def validate_salary_range(self) -> "JobUpdate":
        if self.salary_min is not None and self.salary_max is not None:
            if self.salary_max < self.salary_min:
                raise ValueError("salary_max cannot be less than salary_min.")
        return self


class JobResponse(JobBase):
    id: int
    company_id: int
    company: Optional[CompanySummaryNested] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Backwards compatibility and role aliases
JobRead = JobResponse
JobPublicResponse = JobResponse
JobRecruiterResponse = JobResponse
