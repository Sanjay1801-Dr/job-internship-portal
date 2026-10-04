from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user, get_optional_current_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.internship import (
    InternshipCreate,
    InternshipResponse,
    InternshipUpdate,
    InternshipTypeFilter,
    InternshipSortBy,
)
from app.schemas.job import SortOrder
from app.services.internship_service import internship_service

router = APIRouter(prefix="/internships", tags=["Internships"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]
OptionalUser = Annotated[Optional[User], Depends(get_optional_current_user)]


def check_internship_ownership_or_admin(current_user: User, internship_company_id: int):
    """Enforces that a user is an administrator or a recruiter of the internship's company."""
    if current_user.role == UserRole.ADMIN:
        return
    if current_user.role != UserRole.RECRUITER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation restricted to recruiters or administrators.",
        )
    if current_user.company_id != internship_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot modify an internship belonging to another company.",
        )


# ==============================================================================
# Public Internship Listings & Search
# ==============================================================================

@router.get(
    "",
    response_model=PaginatedResponse[InternshipResponse],
    summary="Search & list internships (Public)",
    description=(
        "Retrieve paginated list of student and early-career internship opportunities with filters. "
        "Supports full-text keyword search across title, description, skills, and employer, "
        "along with multi-facet filters (location, internship type, stipend range, company) "
        "and configurable sorting. Defaults to published and active postings."
    ),
)
def list_internships(
    db: DbSession,
    q: Optional[str] = Query(default=None, description="Free-text search across title, description, requirements, responsibilities, skills, location, company"),
    location: Optional[str] = Query(default=None, description="Filter by location (case-insensitive substring)"),
    city: Optional[str] = Query(default=None, description="Filter by city"),
    state: Optional[str] = Query(default=None, description="Filter by state"),
    country: Optional[str] = Query(default=None, description="Filter by country"),
    internship_type: Optional[InternshipTypeFilter] = Query(default=None, description="Filter by internship type (e.g. SUMMER, REMOTE, CO_OP, FULL_TIME)"),
    company_id: Optional[int] = Query(default=None, ge=1, description="Filter by employer company ID"),
    company_name: Optional[str] = Query(default=None, description="Filter by employer company name (case-insensitive substring)"),
    stipend_min: Optional[float] = Query(default=None, ge=0, description="Minimum stipend threshold"),
    stipend_max: Optional[float] = Query(default=None, ge=0, description="Maximum stipend threshold"),
    skills: Optional[str] = Query(default=None, description="Filter by skills (single or comma-separated, OR semantics)"),
    sort_by: Optional[InternshipSortBy] = Query(default=InternshipSortBy.NEWEST, description="Sort order attribute (relevance, newest, oldest, stipend, title, company)"),
    sort_order: Optional[SortOrder] = Query(default=SortOrder.DESC, description="Sort direction (asc, desc)"),
    is_active: Optional[bool] = Query(default=True, description="Filter active/inactive listings (defaults to True for public)"),
    is_published: Optional[bool] = Query(default=True, description="Filter published listings (defaults to True for public)"),
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page (max 100)"),
) -> PaginatedResponse[InternshipResponse]:
    # Validate stipend range coherence
    if stipend_min is not None and stipend_max is not None and stipend_min > stipend_max:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="stipend_min cannot be greater than stipend_max.",
        )

    items, total = internship_service.get_multi(
        db,
        q=q,
        location=location,
        city=city,
        state=state,
        country=country,
        internship_type=internship_type.value if internship_type else None,
        company_id=company_id,
        company_name=company_name,
        stipend_min=stipend_min,
        stipend_max=stipend_max,
        skills=skills,
        sort_by=sort_by.value if sort_by else "newest",
        sort_order=sort_order.value if sort_order else "desc",
        is_active=is_active,
        is_published=is_published,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.create(
        items=[InternshipResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ==============================================================================
# Recruiter Company Postings (Declared before /{internship_id})
# ==============================================================================

@router.get(
    "/my-company",
    response_model=PaginatedResponse[InternshipResponse],
    summary="List my company's internships (Recruiter)",
    description="Retrieve all internships (draft, published, active, inactive) posted by the authenticated recruiter's company.",
)
def list_my_company_internships(
    current_user: ActiveUser,
    db: DbSession,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[InternshipResponse]:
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

    items, total = internship_service.get_by_company(
        db, company_id=current_user.company_id, page=page, page_size=page_size
    )
    return PaginatedResponse.create(
        items=[InternshipResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ==============================================================================
# Internship Details by ID
# ==============================================================================

@router.get(
    "/{internship_id}",
    response_model=InternshipResponse,
    summary="Get internship by ID (Public / Recruiter)",
    description="Retrieve specific internship program by unique identifier.",
)
def get_internship(
    internship_id: int, current_user: OptionalUser, db: DbSession
) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    is_publicly_visible = internship.is_active and internship.is_published

    if not is_publicly_visible:
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Internship with ID {internship_id} not found.",
            )
        if current_user.role == UserRole.ADMIN:
            pass
        elif (
            current_user.role == UserRole.RECRUITER
            and current_user.company_id == internship.company_id
        ):
            pass
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Internship with ID {internship_id} not found.",
            )

    return InternshipResponse.model_validate(internship)


# ==============================================================================
# Internship Mutation Endpoints
# ==============================================================================

@router.post(
    "",
    response_model=InternshipResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create internship posting (Recruiter/Admin)",
    description="Publish a new internship cohort. Company ID is securely derived for authenticated recruiters.",
)
def create_internship(
    internship_in: InternshipCreate,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can post internships.",
        )

    if current_user.role == UserRole.RECRUITER:
        if not current_user.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Recruiter must be affiliated with a company to post internships.",
            )
        if internship_in.company_id is not None and internship_in.company_id != current_user.company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot post internships for a company other than your affiliated company.",
            )
        target_company_id = current_user.company_id
    else:
        if internship_in.company_id:
            target_company_id = internship_in.company_id
        elif current_user.company_id:
            target_company_id = current_user.company_id
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="company_id must be provided for internship creation.",
            )

    internship = internship_service.create(db, internship_in=internship_in, company_id=target_company_id)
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

    check_internship_ownership_or_admin(current_user, internship.company_id)
    updated = internship_service.update(db, internship=internship, internship_in=internship_in)
    return InternshipResponse.model_validate(updated)


@router.patch(
    "/{internship_id}",
    response_model=InternshipResponse,
    summary="Partial update internship posting (Recruiter/Admin)",
    description="Partially update fields on an existing internship posting.",
)
def patch_internship(
    internship_id: int,
    internship_in: InternshipUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    return update_internship(
        internship_id=internship_id,
        internship_in=internship_in,
        current_user=current_user,
        db=db,
    )


@router.post(
    "/{internship_id}/publish",
    response_model=InternshipResponse,
    summary="Publish internship posting (Recruiter/Admin)",
    description="Make a draft internship listing publicly visible.",
)
def publish_internship(
    internship_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    check_internship_ownership_or_admin(current_user, internship.company_id)
    updated = internship_service.set_published_status(db, internship=internship, is_published=True)
    return InternshipResponse.model_validate(updated)


@router.post(
    "/{internship_id}/unpublish",
    response_model=InternshipResponse,
    summary="Unpublish internship posting (Recruiter/Admin)",
    description="Move an active internship listing back to draft status.",
)
def unpublish_internship(
    internship_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    check_internship_ownership_or_admin(current_user, internship.company_id)
    updated = internship_service.set_published_status(db, internship=internship, is_published=False)
    return InternshipResponse.model_validate(updated)


@router.post(
    "/{internship_id}/activate",
    response_model=InternshipResponse,
    summary="Activate internship posting (Recruiter/Admin)",
    description="Reopen a closed or paused internship program.",
)
def activate_internship(
    internship_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    check_internship_ownership_or_admin(current_user, internship.company_id)
    updated = internship_service.set_active_status(db, internship=internship, is_active=True)
    return InternshipResponse.model_validate(updated)


@router.post(
    "/{internship_id}/deactivate",
    response_model=InternshipResponse,
    summary="Deactivate internship posting (Recruiter/Admin)",
    description="Close or archive an internship program.",
)
def deactivate_internship(
    internship_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> InternshipResponse:
    internship = internship_service.get_by_id(db, internship_id=internship_id)
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Internship with ID {internship_id} not found.",
        )

    check_internship_ownership_or_admin(current_user, internship.company_id)
    updated = internship_service.set_active_status(db, internship=internship, is_active=False)
    return InternshipResponse.model_validate(updated)


@router.delete(
    "/{internship_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete internship posting (Recruiter/Admin)",
    description="Permanently remove an internship cohort listing by ID.",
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

    check_internship_ownership_or_admin(current_user, internship.company_id)
    internship_service.delete(db, internship=internship)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
