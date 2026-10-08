from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator

from app.models.profile import ExperienceType, ProficiencyLevel


def validate_safe_url(url: Optional[str]) -> Optional[str]:
    """Validate that URL does not contain dangerous schemes like javascript: or data:"""
    if not url:
        return None
    trimmed = url.strip()
    if not trimmed:
        return None
    lower = trimmed.lower()
    if lower.startswith(("javascript:", "data:", "vbscript:", "file:")):
        raise ValueError("URL contains a disallowed or insecure scheme.")
    return trimmed


# ==============================================================================
# 1. Skill Schemas
# ==============================================================================

class SkillBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Skill name")


class SkillCreate(SkillBase):
    pass


class SkillResponse(SkillBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class JobseekerSkillCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Skill name to associate")
    proficiency_level: ProficiencyLevel = Field(
        default=ProficiencyLevel.INTERMEDIATE,
        description="Proficiency ranking",
    )
    years_of_experience: float = Field(
        default=0.0,
        ge=0.0,
        le=70.0,
        description="Estimated practical experience in years",
    )


class JobseekerSkillUpdate(BaseModel):
    proficiency_level: Optional[ProficiencyLevel] = None
    years_of_experience: Optional[float] = Field(default=None, ge=0.0, le=70.0)


class JobseekerSkillResponse(BaseModel):
    id: int
    skill_id: int
    skill: SkillResponse
    proficiency_level: ProficiencyLevel
    years_of_experience: float
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 2. Education Schemas
# ==============================================================================

class EducationBase(BaseModel):
    institution: str = Field(..., min_length=1, max_length=255, description="School, university, or academy")
    degree: str = Field(..., min_length=1, max_length=255, description="Degree or diploma earned")
    field_of_study: Optional[str] = Field(default=None, max_length=255)
    start_date: date
    end_date: Optional[date] = None
    is_current: bool = False
    grade: Optional[str] = Field(default=None, max_length=50)
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if not self.is_current and self.end_date and self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date.")
        return self


class EducationCreate(EducationBase):
    pass


class EducationUpdate(BaseModel):
    institution: Optional[str] = Field(default=None, min_length=1, max_length=255)
    degree: Optional[str] = Field(default=None, min_length=1, max_length=255)
    field_of_study: Optional[str] = Field(default=None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: Optional[bool] = None
    grade: Optional[str] = Field(default=None, max_length=50)
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and not self.is_current and self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date.")
        return self


class EducationResponse(EducationBase):
    id: int
    profile_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 3. Work Experience Schemas
# ==============================================================================

class WorkExperienceBase(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=255, description="Employer organization")
    job_title: str = Field(..., min_length=1, max_length=255, description="Professional title")
    employment_type: ExperienceType = Field(default=ExperienceType.FULL_TIME)
    location: Optional[str] = Field(default=None, max_length=255)
    start_date: date
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if not self.is_current and self.end_date and self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date.")
        return self


class WorkExperienceCreate(WorkExperienceBase):
    pass


class WorkExperienceUpdate(BaseModel):
    company_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    job_title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    employment_type: Optional[ExperienceType] = None
    location: Optional[str] = Field(default=None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: Optional[bool] = None
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and not self.is_current and self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date.")
        return self


class WorkExperienceResponse(WorkExperienceBase):
    id: int
    profile_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 4. Project Schemas
# ==============================================================================

class ProjectBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    technologies: Optional[List[str]] = Field(default_factory=list)
    project_url: Optional[str] = Field(default=None, max_length=512)
    github_url: Optional[str] = Field(default=None, max_length=512)
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @field_validator("project_url", "github_url")
    @classmethod
    def check_project_urls(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_url(v)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date.")
        return self


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    technologies: Optional[List[str]] = None
    project_url: Optional[str] = Field(default=None, max_length=512)
    github_url: Optional[str] = Field(default=None, max_length=512)
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @field_validator("project_url", "github_url")
    @classmethod
    def check_project_update_urls(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_url(v)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date.")
        return self


class ProjectResponse(ProjectBase):
    id: int
    profile_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 5. Certification Schemas
# ==============================================================================

class CertificationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    issuing_organization: str = Field(..., min_length=1, max_length=255)
    issue_date: date
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = Field(default=None, max_length=255)
    credential_url: Optional[str] = Field(default=None, max_length=512)

    @field_validator("credential_url")
    @classmethod
    def check_cert_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_url(v)

    @model_validator(mode="after")
    def validate_expiry(self):
        if self.expiry_date and self.issue_date > self.expiry_date:
            raise ValueError("Expiry date cannot be before issue date.")
        return self


class CertificationCreate(CertificationBase):
    pass


class CertificationUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    issuing_organization: Optional[str] = Field(default=None, min_length=1, max_length=255)
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = Field(default=None, max_length=255)
    credential_url: Optional[str] = Field(default=None, max_length=512)

    @field_validator("credential_url")
    @classmethod
    def check_cert_update_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_url(v)

    @model_validator(mode="after")
    def validate_expiry(self):
        if self.issue_date and self.expiry_date and self.issue_date > self.expiry_date:
            raise ValueError("Expiry date cannot be before issue date.")
        return self


class CertificationResponse(CertificationBase):
    id: int
    profile_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ==============================================================================
# 6. Jobseeker Profile Schemas
# ==============================================================================

class ProfileBase(BaseModel):
    headline: Optional[str] = Field(default=None, max_length=255)
    about: Optional[str] = None
    date_of_birth: Optional[date] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    location: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    country: Optional[str] = Field(default=None, max_length=100)
    website_url: Optional[str] = Field(default=None, max_length=512)
    linkedin_url: Optional[str] = Field(default=None, max_length=512)
    github_url: Optional[str] = Field(default=None, max_length=512)
    portfolio_url: Optional[str] = Field(default=None, max_length=512)
    profile_image_url: Optional[str] = Field(default=None, max_length=1024)

    @field_validator("website_url", "linkedin_url", "github_url", "portfolio_url", "profile_image_url")
    @classmethod
    def check_profile_urls(cls, v: Optional[str]) -> Optional[str]:
        return validate_safe_url(v)


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(ProfileBase):
    pass


class ProfileResponse(ProfileBase):
    id: int
    user_id: int
    completion_percentage: int = 0
    skills: List[JobseekerSkillResponse] = Field(default_factory=list)
    educations: List[EducationResponse] = Field(default_factory=list)
    experiences: List[WorkExperienceResponse] = Field(default_factory=list)
    projects: List[ProjectResponse] = Field(default_factory=list)
    certifications: List[CertificationResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ProfileCompletionResponse(BaseModel):
    completion_percentage: int = Field(..., ge=0, le=100)
    breakdown: Dict[str, Dict[str, Any]]
    missing_sections: List[str]
