from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.internship import InternshipCreate, InternshipResponse, InternshipUpdate
from app.services.internship_service import internship_service

router = APIRouter(prefix="/internships", tags=["Internships"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]


@router.get(
    "",
    response_model=PaginatedResponse[InternshipResponse],
    summary="List internships (Public)",
    description="Retrieve paginated list of student and early-career internship opportunities with filters.",
)
def list_internships(
    db: DbSession,
    location: Optional[str] = Query(default=None, description="Filter by location (substring match)"),
    internship_type: Optional[str] = Query(default=None, description="Filter by type (e.g. FULL_TIME, PART_TIME, REMOTE)"),
    is_active: Optional[bool] = Query(default=None, description="Filter active/inactive listings"),
    company_id: Optional[int] = Query(default=None, description="Filter by employer company ID"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[InternshipResponse]:
    items, total = internship_service.get_multi(
        db,
        location=location,
        internship_type=internship_type,
        is_active=is_active,
        company_id=company_id,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(
        items=[InternshipResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{internship_id}",
    response_model=InternshipResponse,
    summary="Get internship by ID (Public)",
    description="Retrieve specific internship program by unique identifier.",
)
def get_internship(internship_id: int, db: DbSession) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )
    return InternshipResponse.model_validate(internship)


@router.post(
    "",
    response_model=InternshipResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create internship posting (Recruiter/Admin)",
    description="Publish a new internship cohort for the recruiter's affiliated company.",
)
def create_internship(
    internship_in: InternshipCreate,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    # Role check
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can post internships.",
        )

    # Recruiter company authorization check
    if current_user.role == UserRole.RECRUITER:
        if not current_user.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Recruiter must be affiliated with a company to post internships.",
            )
        if current_user.company_id != internship_in.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot post internships for a company other than your affiliated company.",
            )

    internship = internship_service.create(db, internship_in=internship_in)
    return InternshipResponse.model_validate(internship)


@router.put(
    "/{internship_id}",
    response_model=InternshipResponse,
    summary="Update internship posting (Recruiter/Admin)",
    description="Update fields on an existing internship posting.",
)
def update_internship(
    internship_id: int,
    internship_in: InternshipUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to modify internships.",
        )
    if current_user.role == UserRole.RECRUITER:
        if current_user.company_id != internship.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify an internship belonging to another company.",
            )

    updated = internship_service.update(db, internship=internship, internship_in=internship_in)
    return InternshipResponse.model_validate(updated)


@router.delete(
    "/{internship_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete internship posting (Recruiter/Admin)",
    description="Remove an internship cohort listing by ID.",
)
def delete_internship(
    internship_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> Response:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete internships.",
        )
    if current_user.role == UserRole.RECRUITER:
        if current_user.company_id != internship.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete an internship belonging to another company.",
            )

    internship_service.delete(db, internship=internship)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
