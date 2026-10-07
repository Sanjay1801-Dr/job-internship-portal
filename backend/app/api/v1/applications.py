from typing import Any, Dict, List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_active_user
from app.models.application import ApplicationStatus
from app.models.user import User
from app.schemas.application import (
    JobApplicationCreate,
    InternshipApplicationCreate,
    ApplicationStatusUpdate,
    ApplicationWithdrawRequest,
    StatusHistoryItem,
    ApplicationResponse,
)
from app.schemas.common import PaginatedResponse
from app.services.application_service import application_service

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post(
    "/jobs/{job_id}",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Apply to Job",
    description="Allows an authenticated JOB_SEEKER to submit an application for an active, published job.",
)
def apply_to_job(
    job_id: int,
    payload: JobApplicationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ApplicationResponse:
    app = application_service.apply_to_job(
        db=db,
        job_id=job_id,
        user=current_user,
        payload=payload,
        background_tasks=background_tasks,
    )
    return application_service.format_application_response(app)


@router.post(
    "/internships/{internship_id}",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Apply to Internship",
    description="Allows an authenticated JOB_SEEKER to submit an application for an active, published internship.",
)
def apply_to_internship(
    internship_id: int,
    payload: InternshipApplicationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ApplicationResponse:
    app = application_service.apply_to_internship(
        db=db,
        internship_id=internship_id,
        user=current_user,
        payload=payload,
        background_tasks=background_tasks,
    )
    return application_service.format_application_response(app)


@router.get(
    "/me",
    response_model=PaginatedResponse[ApplicationResponse],
    status_code=status.HTTP_200_OK,
    summary="Get My Applications",
    description="Returns a paginated list of candidate applications submitted by the current authenticated JOB_SEEKER.",
)
def get_my_applications(
    status: Optional[ApplicationStatus] = Query(None, description="Optional status filter"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> PaginatedResponse[ApplicationResponse]:
    items, total = application_service.get_my_applications(
        db=db,
        user=current_user,
        status_filter=status,
        page=page,
        page_size=page_size,
    )
    formatted = [application_service.format_application_response(app) for app in items]
    return PaginatedResponse.create(items=formatted, total=total, page=page, page_size=page_size)


@router.get(
    "/check",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    summary="Check Application Status for Posting",
    description="Checks if current candidate has already applied to a given job or internship.",
)
def check_application(
    job_id: Optional[int] = Query(None, description="Job ID to check"),
    internship_id: Optional[int] = Query(None, description="Internship ID to check"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Dict[str, Any]:
    app = application_service.check_user_application(
        db=db,
        user=current_user,
        job_id=job_id,
        internship_id=internship_id,
    )
    if app:
        return {
            "has_applied": True,
            "application_id": app.id,
            "status": app.status.value,
            "applied_at": app.applied_at.isoformat() if app.applied_at else None,
        }
    return {
        "has_applied": False,
        "application_id": None,
        "status": None,
        "applied_at": None,
    }


@router.get(
    "/company",
    response_model=PaginatedResponse[ApplicationResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Company Applications",
    description="Returns a paginated list of candidate applications for postings owned by the authenticated recruiter's company (or all for admin).",
)
def get_company_applications(
    status: Optional[ApplicationStatus] = Query(None, description="Filter by application status"),
    job_id: Optional[int] = Query(None, description="Filter by specific job ID"),
    internship_id: Optional[int] = Query(None, description="Filter by specific internship ID"),
    job: Optional[int] = Query(None, description="Alias for job_id"),
    internship: Optional[int] = Query(None, description="Alias for internship_id"),
    application_type: Optional[str] = Query(None, description="Filter by type ('JOB' or 'INTERNSHIP')"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> PaginatedResponse[ApplicationResponse]:
    effective_job_id = job_id or job
    effective_internship_id = internship_id or internship
    items, total = application_service.get_company_applications(
        db=db,
        user=current_user,
        status_filter=status,
        job_id=effective_job_id,
        internship_id=effective_internship_id,
        application_type=application_type,
        page=page,
        page_size=page_size,
    )
    formatted = [application_service.format_application_response(app) for app in items]
    return PaginatedResponse.create(items=formatted, total=total, page=page, page_size=page_size)


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Application Details",
    description="Returns detailed application view. Accessible only by the owning jobseeker, the recruiter of the posting company, or an administrator.",
)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ApplicationResponse:
    app = application_service.get_application_by_id(
        db=db,
        application_id=application_id,
        user=current_user,
    )
    return application_service.format_application_response(app, include_history=True)


@router.get(
    "/{application_id}/history",
    response_model=List[StatusHistoryItem],
    status_code=status.HTTP_200_OK,
    summary="Get Application Status History",
    description="Returns the append-only chronological status audit trail for an application. Accessible only by the owning candidate, the recruiter of the posting company, or an administrator.",
)
def get_application_history(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[StatusHistoryItem]:
    history_records = application_service.get_application_history(
        db=db,
        application_id=application_id,
        user=current_user,
    )
    return [application_service.format_status_history_item(h) for h in history_records]


@router.post(
    "/{application_id}/withdraw",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
    summary="Withdraw Application",
    description="Allows a candidate to withdraw their own submitted/active application with optional reason.",
)
def withdraw_application(
    application_id: int,
    payload: Optional[ApplicationWithdrawRequest] = None,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ApplicationResponse:
    reason = payload.reason if payload else None
    app = application_service.withdraw_application(
        db=db,
        application_id=application_id,
        user=current_user,
        reason=reason,
        background_tasks=background_tasks,
    )
    return application_service.format_application_response(app, include_history=True)


@router.patch(
    "/{application_id}/status",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
    summary="Update Application Status",
    description="Allows a recruiter of the owning company (or admin) to update an application review status with an optional comment.",
)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ApplicationResponse:
    app = application_service.update_application_status(
        db=db,
        application_id=application_id,
        new_status=payload.status,
        user=current_user,
        comment=payload.comment,
        background_tasks=background_tasks,
    )
    return application_service.format_application_response(app, include_history=True)


@router.get(
    "/{application_id}/resume",
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
    summary="Download Application Resume",
    description="Allows the applying candidate or recruiter of the posting company (or admin) to download the resume attached to this application.",
)
def download_application_resume(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> FileResponse:
    return application_service.get_application_resume_response(
        db=db,
        application_id=application_id,
        user=current_user,
    )
