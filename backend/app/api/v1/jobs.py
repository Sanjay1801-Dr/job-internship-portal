from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user, get_optional_current_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.job import (
    JobCreate,
    JobResponse,
    JobUpdate,
    EmploymentTypeFilter,
    ExperienceLevelFilter,
    JobSortBy,
    SortOrder,
)
from app.services.job_service import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]
OptionalUser = Annotated[Optional[User], Depends(get_optional_current_user)]


def check_job_ownership_or_admin(current_user: User, job_company_id: int):
    """Enforces that a user is an administrator or a recruiter of the job's company."""
    if current_user.role == UserRole.ADMIN:
        return
    if current_user.role != UserRole.RECRUITER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation restricted to recruiters or administrators.",
        )
    if current_user.company_id != job_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot modify a job belonging to another company.",
        )


# ==============================================================================
# Public Job Listings & Search
# ==============================================================================

@router.get(
    "",
    response_model=PaginatedResponse[JobResponse],
    summary="Search & list job postings (Public)",
    description=(
        "Retrieve paginated list of job openings matching search criteria. "
        "Supports full-text keyword search across title, description, skills, and employer, "
        "along with multi-facet filters (location, employment type, experience level, salary range, company) "
        "and configurable sorting. Defaults to published and active postings."
    ),
)
def list_jobs(
    db: DbSession,
    q: Optional[str] = Query(default=None, description="Free-text search across title, description, requirements, responsibilities, skills, location, company"),
    location: Optional[str] = Query(default=None, description="Filter by location (case-insensitive substring)"),
    city: Optional[str] = Query(default=None, description="Filter by city"),
    state: Optional[str] = Query(default=None, description="Filter by state"),
    country: Optional[str] = Query(default=None, description="Filter by country"),
    employment_type: Optional[EmploymentTypeFilter] = Query(default=None, description="Filter by employment type (e.g. FULL_TIME, CONTRACT, REMOTE)"),
    experience_level: Optional[ExperienceLevelFilter] = Query(default=None, description="Filter by experience level (e.g. ENTRY, MID, SENIOR, LEAD)"),
    company_id: Optional[int] = Query(default=None, ge=1, description="Filter by employer company ID"),
    company_name: Optional[str] = Query(default=None, description="Filter by employer company name (case-insensitive substring)"),
    salary_min: Optional[float] = Query(default=None, ge=0, description="Minimum salary threshold"),
    salary_max: Optional[float] = Query(default=None, ge=0, description="Maximum salary budget"),
    skills: Optional[str] = Query(default=None, description="Filter by skills (single or comma-separated, OR semantics)"),
    sort_by: Optional[JobSortBy] = Query(default=JobSortBy.NEWEST, description="Sort order attribute (relevance, newest, oldest, salary, title, company)"),
    sort_order: Optional[SortOrder] = Query(default=SortOrder.DESC, description="Sort direction (asc, desc)"),
    is_active: Optional[bool] = Query(default=True, description="Filter active/inactive listings (defaults to True for public)"),
    is_published: Optional[bool] = Query(default=True, description="Filter published listings (defaults to True for public)"),
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page (max 100)"),
) -> PaginatedResponse[JobResponse]:
    # Validate salary range coherence
    if salary_min is not None and salary_max is not None and salary_min > salary_max:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="salary_min cannot be greater than salary_max.",
        )

    items, total = job_service.get_multi(
        db,
        q=q,
        location=location,
        city=city,
        state=state,
        country=country,
        employment_type=employment_type.value if employment_type else None,
        experience_level=experience_level.value if experience_level else None,
        company_id=company_id,
        company_name=company_name,
        salary_min=salary_min,
        salary_max=salary_max,
        skills=skills,
        sort_by=sort_by.value if sort_by else "newest",
        sort_order=sort_order.value if sort_order else "desc",
        is_active=is_active,
        is_published=is_published,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(
        items=[JobResponse.model_validate(j) for j in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ==============================================================================
# Recruiter Company Postings (Declared before /{job_id})
# ==============================================================================

@router.get(
    "/my-company",
    response_model=PaginatedResponse[JobResponse],
    summary="List my company's jobs (Recruiter)",
    description="Retrieve all jobs (draft, published, active, inactive) posted by the authenticated recruiter's company.",
)
def list_my_company_jobs(
    current_user: ActiveUser,
    db: DbSession,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[JobResponse]:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can view company postings.",
        )
    if not current_user.company_id and current_user.role == UserRole.RECRUITER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Recruiter is not associated with any company.",
        )

    items, total = job_service.get_by_company(
        db, company_id=current_user.company_id, page=page, page_size=page_size
    )
    return PaginatedResponse.create(
        items=[JobResponse.model_validate(j) for j in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ==============================================================================
# Job Details by ID
# ==============================================================================

@router.get(
    "/{job_id}",
    response_model=JobResponse,
    summary="Get job by ID (Public / Recruiter)",
    description="Retrieve specific job listing. Public visitors can only view published and active postings.",
)
def get_job(job_id: int, current_user: OptionalUser, db: DbSession) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    # Public visibility: active AND published
    is_publicly_visible = job.is_active and job.is_published

    if not is_publicly_visible:
        # If not publicly visible, must be an authorized recruiter of that company or admin
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job with ID {job_id} not found.",
            )
        if current_user.role == UserRole.ADMIN:
            pass  # Admin can view
        elif current_user.role == UserRole.RECRUITER and current_user.company_id == job.company_id:
            pass  # Recruiter of this company can view
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job with ID {job_id} not found.",
            )

    return JobResponse.model_validate(job)


# ==============================================================================
# Job Mutation Endpoints
# ==============================================================================

@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create job posting (Recruiter/Admin)",
    description="Create a new career opportunity. Company ID is securely derived for authenticated recruiters.",
)
def create_job(
    job_in: JobCreate,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can post jobs.",
        )

    if current_user.role == UserRole.RECRUITER:
        if not current_user.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Recruiter must be affiliated with a company to post jobs.",
            )
        if job_in.company_id is not None and job_in.company_id != current_user.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot post jobs for a company other than your affiliated company.",
            )
        target_company_id = current_user.company_id
    else:
        # Admin
        if job_in.company_id:
            target_company_id = job_in.company_id
        elif current_user.company_id:
            target_company_id = current_user.company_id
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="company_id must be provided for job creation.",
            )

    job = job_service.create(db, job_in=job_in, company_id=target_company_id)
    return JobResponse.model_validate(job)


@router.put(
    "/{job_id}",
    response_model=JobResponse,
    summary="Update job posting (Recruiter/Admin)",
    description="Update fields on an existing job posting.",
)
def update_job(
    job_id: int,
    job_in: JobUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    check_job_ownership_or_admin(current_user, job.company_id)

    updated = job_service.update(db, job=job, job_in=job_in)
    return JobResponse.model_validate(updated)


@router.patch(
    "/{job_id}",
    response_model=JobResponse,
    summary="Partial update job posting (Recruiter/Admin)",
    description="Partially update fields on an existing job posting.",
)
def patch_job(
    job_id: int,
    job_in: JobUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    return update_job(job_id=job_id, job_in=job_in, current_user=current_user, db=db)


@router.post(
    "/{job_id}/publish",
    response_model=JobResponse,
    summary="Publish job posting (Recruiter/Admin)",
    description="Make a draft job posting publicly discoverable.",
)
def publish_job(
    job_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    check_job_ownership_or_admin(current_user, job.company_id)
    updated = job_service.set_published_status(db, job=job, is_published=True)
    return JobResponse.model_validate(updated)


@router.post(
    "/{job_id}/unpublish",
    response_model=JobResponse,
    summary="Unpublish job posting (Recruiter/Admin)",
    description="Withdraw a job posting back into draft state.",
)
def unpublish_job(
    job_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    check_job_ownership_or_admin(current_user, job.company_id)
    updated = job_service.set_published_status(db, job=job, is_published=False)
    return JobResponse.model_validate(updated)


@router.post(
    "/{job_id}/activate",
    response_model=JobResponse,
    summary="Activate job posting (Recruiter/Admin)",
    description="Reopen a closed or paused job posting.",
)
def activate_job(
    job_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    check_job_ownership_or_admin(current_user, job.company_id)
    updated = job_service.set_active_status(db, job=job, is_active=True)
    return JobResponse.model_validate(updated)


@router.post(
    "/{job_id}/deactivate",
    response_model=JobResponse,
    summary="Deactivate job posting (Recruiter/Admin)",
    description="Close or pause a job listing from candidate applications.",
)
def deactivate_job(
    job_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    check_job_ownership_or_admin(current_user, job.company_id)
    updated = job_service.set_active_status(db, job=job, is_active=False)
    return JobResponse.model_validate(updated)


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete job posting (Recruiter/Admin)",
    description="Permanently remove a job listing by ID.",
)
def delete_job(
    job_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> Response:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )

    check_job_ownership_or_admin(current_user, job.company_id)
    job_service.delete(db, job=job)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
