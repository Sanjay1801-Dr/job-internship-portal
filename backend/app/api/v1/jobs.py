from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.job import JobCreate, JobResponse, JobUpdate
from app.services.job_service import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]


@router.get(
    "",
    response_model=PaginatedResponse[JobResponse],
    summary="List job postings (Public)",
    description="Retrieve paginated list of job openings with optional filters for location, type, experience, and status.",
)
def list_jobs(
    db: DbSession,
    location: Optional[str] = Query(default=None, description="Filter by location (case-insensitive substring)"),
    employment_type: Optional[str] = Query(default=None, description="Filter by type (e.g., FULL_TIME, CONTRACT, REMOTE)"),
    experience_level: Optional[str] = Query(default=None, description="Filter by level (e.g., ENTRY, MID, SENIOR)"),
    is_active: Optional[bool] = Query(default=None, description="Filter active/inactive listings"),
    company_id: Optional[int] = Query(default=None, description="Filter by employer company ID"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[JobResponse]:
    items, total = job_service.get_multi(
        db,
        location=location,
        employment_type=employment_type,
        experience_level=experience_level,
        is_active=is_active,
        company_id=company_id,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(
        items=[JobResponse.model_validate(j) for j in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{job_id}",
    response_model=JobResponse,
    summary="Get job by ID (Public)",
    description="Retrieve specific job listing by unique identifier.",
)
def get_job(job_id: int, db: DbSession) -> JobResponse:
    job = job_service.get_by_id(db, job_id=job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found.",
        )
    return JobResponse.model_validate(job)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create job posting (Recruiter/Admin)",
    description="Publish a new career opportunity for the recruiter's affiliated company.",
)
def create_job(
    job_in: JobCreate,
    current_user: ActiveUser,
    db: DbSession,
) -> JobResponse:
    # Role check
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can post jobs.",
        )

    # Recruiter company authorization check
    if current_user.role == UserRole.RECRUITER:
        if not current_user.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Recruiter must be affiliated with a company to post jobs.",
            )
        if current_user.company_id != job_in.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot post jobs for a company other than your affiliated company.",
            )

    job = job_service.create(db, job_in=job_in)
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

    # Role and company authorization check
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to modify jobs.",
        )
    if current_user.role == UserRole.RECRUITER:
        if current_user.company_id != job.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify a job belonging to another company.",
            )

    updated = job_service.update(db, job=job, job_in=job_in)
    return JobResponse.model_validate(updated)


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete job posting (Recruiter/Admin)",
    description="Remove a job listing by ID.",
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

    # Role and company authorization check
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete jobs.",
        )
    if current_user.role == UserRole.RECRUITER:
        if current_user.company_id != job.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete a job belonging to another company.",
            )

    job_service.delete(db, job=job)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
