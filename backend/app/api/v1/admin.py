from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import require_admin
from app.models.user import User, UserRole
from app.models.application import ApplicationStatus
from app.services.admin_service import admin_service
from app.schemas.common import PaginatedResponse
from app.schemas.admin import (
    AdminDashboardStatsResponse,
    AdminRecentActivityResponse,
    AdminUserResponse,
    AdminUserDetailResponse,
    UserStatusUpdate,
    AdminCompanyResponse,
    AdminCompanyDetailResponse,
    CompanyStatusUpdate,
    AdminJobResponse,
    AdminInternshipResponse,
)
from app.schemas.job import JobResponse
from app.schemas.internship import InternshipResponse
from app.schemas.application import ApplicationResponse

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)


# -----------------------------------------------------------------------------
# 1. Platform Statistics & Overview
# -----------------------------------------------------------------------------
@router.get(
    "/dashboard/stats",
    response_model=AdminDashboardStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Admin Dashboard Statistics",
    description="Returns platform-wide aggregates including total users, postings, and application stages.",
)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> AdminDashboardStatsResponse:
    return admin_service.get_dashboard_stats(db)


@router.get(
    "/dashboard/recent-activity",
    response_model=AdminRecentActivityResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Recent Platform Activity",
    description="Returns top 10 recent users, job openings, internship cohorts, and candidate applications.",
)
def get_recent_activity(
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> AdminRecentActivityResponse:
    return admin_service.get_recent_activity(db)


# -----------------------------------------------------------------------------
# 2. User Management
# -----------------------------------------------------------------------------
@router.get(
    "/users",
    response_model=PaginatedResponse[AdminUserResponse],
    status_code=status.HTTP_200_OK,
    summary="List All Users",
    description="Paginated list of platform users with search, role, and active status filters.",
)
def list_users(
    search: Optional[str] = Query(None, description="Search by name or email"),
    role: Optional[UserRole] = Query(None, description="Filter by user role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> PaginatedResponse[AdminUserResponse]:
    items, total = admin_service.list_users(
        db=db,
        search=search,
        role=role,
        is_active=is_active,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/users/{user_id}",
    response_model=AdminUserDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get User Details",
    description="Returns user details along with profile or employer affiliation context.",
)
def get_user_details(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> AdminUserDetailResponse:
    return admin_service.get_user_details(db, user_id=user_id)


@router.patch(
    "/users/{user_id}/status",
    response_model=AdminUserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update User Active Status",
    description="Activate or deactivate a user account. Admins cannot deactivate their own account.",
)
def update_user_status(
    user_id: int,
    payload: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> AdminUserResponse:
    updated_user = admin_service.update_user_status(
        db=db,
        target_user_id=user_id,
        is_active=payload.is_active,
        current_admin=current_admin,
    )
    return AdminUserResponse(
        id=updated_user.id,
        full_name=updated_user.full_name,
        email=updated_user.email,
        role=updated_user.role,
        phone=updated_user.phone,
        profile_image=updated_user.profile_image,
        is_active=updated_user.is_active,
        is_verified=updated_user.is_verified,
        company_id=updated_user.company_id,
        company_name=updated_user.company.name if updated_user.company else None,
        created_at=updated_user.created_at,
        updated_at=updated_user.updated_at,
    )


# -----------------------------------------------------------------------------
# 3. Company Management
# -----------------------------------------------------------------------------
@router.get(
    "/companies",
    response_model=PaginatedResponse[AdminCompanyResponse],
    status_code=status.HTTP_200_OK,
    summary="List All Companies",
    description="Paginated list of employer organizations with search and status filtering.",
)
def list_companies(
    search: Optional[str] = Query(None, description="Search company name, industry, or location"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> PaginatedResponse[AdminCompanyResponse]:
    items, total = admin_service.list_companies(
        db=db,
        search=search,
        is_active=is_active,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/companies/{company_id}",
    response_model=AdminCompanyDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Company Details",
    description="Detailed employer company profile, recruiter list, and aggregate posting counts.",
)
def get_company_details(
    company_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> AdminCompanyDetailResponse:
    return admin_service.get_company_details(db, company_id=company_id)


@router.patch(
    "/companies/{company_id}/status",
    response_model=AdminCompanyResponse,
    status_code=status.HTTP_200_OK,
    summary="Update Company Status",
    description="Safely activate or deactivate an employer company without deleting historic postings.",
)
def update_company_status(
    company_id: int,
    payload: CompanyStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> AdminCompanyResponse:
    c = admin_service.update_company_status(
        db=db,
        company_id=company_id,
        is_active=payload.is_active,
    )
    return AdminCompanyResponse(
        id=c.id,
        name=c.name,
        industry=c.industry,
        location=c.location,
        website=c.website,
        company_size=c.company_size,
        founded_year=c.founded_year,
        is_active=c.is_active,
        recruiter_count=len(c.recruiters) if hasattr(c, "recruiters") and c.recruiters else 0,
        job_count=len(c.jobs) if hasattr(c, "jobs") and c.jobs else 0,
        internship_count=len(c.internships) if hasattr(c, "internships") and c.internships else 0,
        created_at=c.created_at,
    )


# -----------------------------------------------------------------------------
# 4. Job Management & Moderation
# -----------------------------------------------------------------------------
@router.get(
    "/jobs",
    response_model=PaginatedResponse[AdminJobResponse],
    status_code=status.HTTP_200_OK,
    summary="List All Jobs",
    description="Global job openings view with search, company filter, and publication status.",
)
def list_jobs(
    search: Optional[str] = Query(None, description="Search title or location"),
    company_id: Optional[int] = Query(None, description="Filter by company ID"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_published: Optional[bool] = Query(None, description="Filter by published status"),
    employment_type: Optional[str] = Query(None, description="Filter by employment type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> PaginatedResponse[AdminJobResponse]:
    items, total = admin_service.list_jobs(
        db=db,
        search=search,
        company_id=company_id,
        is_active=is_active,
        is_published=is_published,
        employment_type=employment_type,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/jobs/{job_id}",
    response_model=JobResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Job Details",
    description="Retrieve comprehensive job details for administrative moderation.",
)
def get_job_details(
    job_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> JobResponse:
    job, _ = admin_service.get_job_details(db, job_id=job_id)
    return JobResponse.model_validate(job)


@router.patch(
    "/jobs/{job_id}/publish",
    response_model=JobResponse,
    status_code=status.HTTP_200_OK,
    summary="Publish Job Opening",
    description="Moderate job to published status.",
)
def publish_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> JobResponse:
    job = admin_service.moderate_job(db, job_id=job_id, is_published=True)
    return JobResponse.model_validate(job)


@router.patch(
    "/jobs/{job_id}/unpublish",
    response_model=JobResponse,
    status_code=status.HTTP_200_OK,
    summary="Unpublish Job Opening",
    description="Moderate job to draft/unpublished status.",
)
def unpublish_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> JobResponse:
    job = admin_service.moderate_job(db, job_id=job_id, is_published=False)
    return JobResponse.model_validate(job)


@router.patch(
    "/jobs/{job_id}/activate",
    response_model=JobResponse,
    status_code=status.HTTP_200_OK,
    summary="Activate Job Opening",
    description="Activate an existing job opening.",
)
def activate_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> JobResponse:
    job = admin_service.moderate_job(db, job_id=job_id, is_active=True)
    return JobResponse.model_validate(job)


@router.patch(
    "/jobs/{job_id}/deactivate",
    response_model=JobResponse,
    status_code=status.HTTP_200_OK,
    summary="Deactivate Job Opening",
    description="Deactivate a job opening to pause incoming applications.",
)
def deactivate_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> JobResponse:
    job = admin_service.moderate_job(db, job_id=job_id, is_active=False)
    return JobResponse.model_validate(job)


# -----------------------------------------------------------------------------
# 5. Internship Management & Moderation
# -----------------------------------------------------------------------------
@router.get(
    "/internships",
    response_model=PaginatedResponse[AdminInternshipResponse],
    status_code=status.HTTP_200_OK,
    summary="List All Internships",
    description="Global internship cohort view with search, company filter, and publication status.",
)
def list_internships(
    search: Optional[str] = Query(None, description="Search title or location"),
    company_id: Optional[int] = Query(None, description="Filter by company ID"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_published: Optional[bool] = Query(None, description="Filter by published status"),
    internship_type: Optional[str] = Query(None, description="Filter by internship type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> PaginatedResponse[AdminInternshipResponse]:
    items, total = admin_service.list_internships(
        db=db,
        search=search,
        company_id=company_id,
        is_active=is_active,
        is_published=is_published,
        internship_type=internship_type,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/internships/{internship_id}",
    response_model=InternshipResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Internship Details",
    description="Retrieve comprehensive internship details for administrative moderation.",
)
def get_internship_details(
    internship_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> InternshipResponse:
    internship, _ = admin_service.get_internship_details(db, internship_id=internship_id)
    return InternshipResponse.model_validate(internship)


@router.patch(
    "/internships/{internship_id}/publish",
    response_model=InternshipResponse,
    status_code=status.HTTP_200_OK,
    summary="Publish Internship Cohort",
    description="Moderate internship cohort to published status.",
)
def publish_internship(
    internship_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> InternshipResponse:
    internship = admin_service.moderate_internship(db, internship_id=internship_id, is_published=True)
    return InternshipResponse.model_validate(internship)


@router.patch(
    "/internships/{internship_id}/unpublish",
    response_model=InternshipResponse,
    status_code=status.HTTP_200_OK,
    summary="Unpublish Internship Cohort",
    description="Moderate internship cohort to draft/unpublished status.",
)
def unpublish_internship(
    internship_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> InternshipResponse:
    internship = admin_service.moderate_internship(db, internship_id=internship_id, is_published=False)
    return InternshipResponse.model_validate(internship)


@router.patch(
    "/internships/{internship_id}/activate",
    response_model=InternshipResponse,
    status_code=status.HTTP_200_OK,
    summary="Activate Internship Cohort",
    description="Activate an internship cohort.",
)
def activate_internship(
    internship_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> InternshipResponse:
    internship = admin_service.moderate_internship(db, internship_id=internship_id, is_active=True)
    return InternshipResponse.model_validate(internship)


@router.patch(
    "/internships/{internship_id}/deactivate",
    response_model=InternshipResponse,
    status_code=status.HTTP_200_OK,
    summary="Deactivate Internship Cohort",
    description="Deactivate an internship cohort to stop new applications.",
)
def deactivate_internship(
    internship_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> InternshipResponse:
    internship = admin_service.moderate_internship(db, internship_id=internship_id, is_active=False)
    return InternshipResponse.model_validate(internship)


# -----------------------------------------------------------------------------
# 6. Global Application Oversight
# -----------------------------------------------------------------------------
@router.get(
    "/applications",
    response_model=PaginatedResponse[ApplicationResponse],
    status_code=status.HTTP_200_OK,
    summary="Global Applications List",
    description="Monitor all applications across the platform with candidate search, status, and company filters.",
)
def list_applications(
    search: Optional[str] = Query(None, description="Search candidate name or email"),
    status: Optional[ApplicationStatus] = Query(None, description="Filter by application status"),
    company_id: Optional[int] = Query(None, description="Filter by company ID"),
    job_id: Optional[int] = Query(None, description="Filter by job ID"),
    internship_id: Optional[int] = Query(None, description="Filter by internship ID"),
    application_type: Optional[str] = Query(None, description="Filter by type ('JOB' or 'INTERNSHIP')"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> PaginatedResponse[ApplicationResponse]:
    items, total = admin_service.list_applications(
        db=db,
        search=search,
        status_filter=status,
        company_id=company_id,
        job_id=job_id,
        internship_id=internship_id,
        application_type=application_type,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Application Oversight Details",
    description="View full application details including complete status change history audit trail.",
)
def get_application_details(
    application_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> ApplicationResponse:
    return admin_service.get_application_details(db, application_id=application_id)
