from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.core.rate_limiter import rate_limit_upload
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.resume import ResumeResponse
from app.services.resume_service import resume_service

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post(
    "",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_upload)],
    summary="Upload Resume",
    description="Allows an authenticated JOB_SEEKER to upload a new resume (.pdf or .docx, max 5 MB).",
)
def upload_resume(
    file: UploadFile = File(..., description="Resume document (.pdf or .docx, max 5MB)"),
    set_default: bool = Form(False, description="Set this resume as candidate default"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ResumeResponse:
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only job seekers are permitted to upload resumes."
        )

    resume = resume_service.upload_resume(
        db=db,
        user=current_user,
        upload_file=file,
        set_default=set_default,
    )
    return resume_service.format_resume_response(resume)


@router.get(
    "/me",
    response_model=List[ResumeResponse],
    status_code=status.HTTP_200_OK,
    summary="List My Resumes",
    description="Returns all uploaded resumes belonging to the authenticated candidate, ordered with default first.",
)
def get_my_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[ResumeResponse]:
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only job seekers can view their resume library."
        )

    resumes = resume_service.get_user_resumes(db=db, user=current_user)
    return [resume_service.format_resume_response(r) for r in resumes]


@router.get(
    "/{resume_id}",
    response_model=ResumeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Resume Metadata",
    description="Retrieves metadata for a specific resume belonging to the authenticated candidate.",
)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ResumeResponse:
    resume = resume_service.get_user_resume(db=db, resume_id=resume_id, user=current_user)
    return resume_service.format_resume_response(resume)


@router.get(
    "/{resume_id}/download",
    response_class=FileResponse,
    status_code=status.HTTP_200_OK,
    summary="Download Resume",
    description="Downloads the binary file of an owned resume. Non-owners and recruiters are forbidden.",
)
def download_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> FileResponse:
    resume = resume_service.get_user_resume(db=db, resume_id=resume_id, user=current_user)
    return resume_service.get_download_response(resume)


@router.patch(
    "/{resume_id}/default",
    response_model=ResumeResponse,
    status_code=status.HTTP_200_OK,
    summary="Set Default Resume",
    description="Marks a resume as the user's primary/default resume, automatically unsetting any previous default.",
)
def set_default_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ResumeResponse:
    resume = resume_service.set_default_resume(db=db, resume_id=resume_id, user=current_user)
    return resume_service.format_resume_response(resume)


@router.put(
    "/{resume_id}",
    response_model=ResumeResponse,
    status_code=status.HTTP_200_OK,
    summary="Replace Resume File",
    description="Replaces an existing resume's physical file while preserving its ID and default state.",
)
def replace_resume(
    resume_id: int,
    file: UploadFile = File(..., description="Replacement resume document (.pdf or .docx)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ResumeResponse:
    resume = resume_service.replace_resume(
        db=db,
        resume_id=resume_id,
        user=current_user,
        upload_file=file
    )
    return resume_service.format_resume_response(resume)


@router.delete(
    "/{resume_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete Resume",
    description="Deletes a resume record and cleans up the stored file. Safely unlinks referencing applications without deleting them.",
)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    return resume_service.delete_resume(db=db, resume_id=resume_id, user=current_user)
