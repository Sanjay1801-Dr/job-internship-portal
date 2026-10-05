from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.models.user import UserRole
from app.models.application import ApplicationStatus
from app.schemas.profile import ProfileResponse
from app.schemas.company import CompanyResponse


# -------------------------------------------------------------
# Dashboard Statistics Schemas
# -------------------------------------------------------------
class AdminDashboardStatsResponse(BaseModel):
    total_users: int = 0
    total_jobseekers: int = 0
    total_recruiters: int = 0
    total_companies: int = 0
    total_jobs: int = 0
    total_internships: int = 0
    total_applications: int = 0
    active_jobs: int = 0
    active_internships: int = 0
    published_jobs: int = 0
    published_internships: int = 0

    # Application status breakdown
    submitted_applications: int = 0
    under_review_applications: int = 0
    shortlisted_applications: int = 0
    interview_applications: int = 0
    accepted_applications: int = 0
    rejected_applications: int = 0
    withdrawn_applications: int = 0


class RecentUserItem(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecentJobItem(BaseModel):
    id: int
    title: str
    company_id: int
    company_name: str
    is_active: bool
    is_published: bool
    created_at: datetime


class RecentInternshipItem(BaseModel):
    id: int
    title: str
    company_id: int
    company_name: str
    is_active: bool
    is_published: bool
    created_at: datetime


class RecentApplicationItem(BaseModel):
    id: int
    applicant_name: str
    applicant_email: str
    posting_title: str
    company_name: str
    target_type: str
    status: str
    applied_at: datetime


class AdminRecentActivityResponse(BaseModel):
    users: List[RecentUserItem] = []
    jobs: List[RecentJobItem] = []
    internships: List[RecentInternshipItem] = []
    applications: List[RecentApplicationItem] = []


# -------------------------------------------------------------
# User Management Schemas
# -------------------------------------------------------------
class AdminUserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: UserRole
    phone: Optional[str] = None
    profile_image: Optional[str] = None
    is_active: bool
    is_verified: bool
    company_id: Optional[int] = None
    company_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminUserDetailResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: UserRole
    phone: Optional[str] = None
    profile_image: Optional[str] = None
    is_active: bool
    is_verified: bool
    company_id: Optional[int] = None
    company_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    # Role-specific contextual data
    profile: Optional[ProfileResponse] = None
    application_count: int = 0
    company: Optional[CompanyResponse] = None
    posted_jobs_count: int = 0
    posted_internships_count: int = 0


class UserStatusUpdate(BaseModel):
    is_active: bool = Field(..., description="Target active status for the user account")


# -------------------------------------------------------------
# Company Management Schemas
# -------------------------------------------------------------
class AdminCompanyResponse(BaseModel):
    id: int
    name: str
    industry: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    company_size: Optional[str] = None
    founded_year: Optional[int] = None
    is_active: bool
    recruiter_count: int = 0
    job_count: int = 0
    internship_count: int = 0
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminCompanyDetailResponse(BaseModel):
    id: int
    name: str
    legal_name: Optional[str] = None
    description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    founded_year: Optional[int] = None
    website: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    logo_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    twitter_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    recruiter_count: int = 0
    job_count: int = 0
    internship_count: int = 0
    application_count: int = 0
    recruiters: List[AdminUserResponse] = []


class CompanyStatusUpdate(BaseModel):
    is_active: bool = Field(..., description="Target active status for the company")


# -------------------------------------------------------------
# Job & Internship Moderation Schemas
# -------------------------------------------------------------
class AdminJobResponse(BaseModel):
    id: int
    company_id: int
    company_name: str
    title: str
    location: str
    employment_type: str
    experience_level: str
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    is_active: bool
    is_published: bool
    application_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminInternshipResponse(BaseModel):
    id: int
    company_id: int
    company_name: str
    title: str
    location: str
    duration: str
    stipend: Optional[str] = None
    internship_type: str
    is_active: bool
    is_published: bool
    application_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ModerationStatusUpdate(BaseModel):
    is_active: Optional[bool] = None
    is_published: Optional[bool] = None
