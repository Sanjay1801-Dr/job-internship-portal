from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.company import (
    CompanyCreate,
    CompanyResponse,
    CompanyUpdate,
    CompanyCompletionResponse,
    CompanySummaryResponse,
)
from app.services.company_service import company_service

router = APIRouter(prefix="/companies", tags=["Companies"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]


# ==============================================================================
# Public Endpoints
# ==============================================================================

@router.get(
    "",
    response_model=PaginatedResponse[CompanyResponse],
    summary="List companies",
    description="Retrieve paginated list of employer organizations with optional filtering.",
)
def list_companies(
    db: DbSession,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
    name: Optional[str] = Query(default=None, description="Filter by company name substring"),
    industry: Optional[str] = Query(default=None, description="Filter by industry"),
    location: Optional[str] = Query(default=None, description="Filter by location"),
    city: Optional[str] = Query(default=None, description="Filter by city"),
    state: Optional[str] = Query(default=None, description="Filter by state"),
    country: Optional[str] = Query(default=None, description="Filter by country"),
    company_size: Optional[str] = Query(default=None, description="Filter by company size tier"),
    is_active: Optional[bool] = Query(default=None, description="Filter by active status"),
) -> PaginatedResponse[CompanyResponse]:
    items, total = company_service.get_multi(
        db,
        page=page,
        page_size=page_size,
        name=name,
        industry=industry,
        location=location,
        city=city,
        state=state,
        country=country,
        company_size=company_size,
        is_active=is_active,
    )
    return PaginatedResponse.create(
        items=[CompanyResponse.model_validate(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ==============================================================================
# Recruiter Company Endpoints (placed before /{company_id})
# ==============================================================================

@router.get(
    "/me",
    response_model=CompanyResponse,
    summary="Get current recruiter company",
    description="Retrieve the employer profile associated with the authenticated recruiter.",
)
def get_my_company(
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can access company profile management.",
        )

    if not current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No company associated with current recruiter profile. Please register a company first.",
        )

    company = company_service.get_by_id(db, company_id=current_user.company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated company was not found.",
        )

    return CompanyResponse.model_validate(company)


@router.get(
    "/me/summary",
    response_model=CompanySummaryResponse,
    summary="Get company dashboard summary",
    description="Retrieve company profile completion and posting statistics for recruiter dashboard.",
)
def get_my_company_summary(
    current_user: ActiveUser,
    db: DbSession,
) -> CompanySummaryResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can view company summary statistics.",
        )

    if not current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No company associated with current recruiter profile.",
        )

    company = company_service.get_by_id(db, company_id=current_user.company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated company was not found.",
        )

    return company_service.get_summary(db, company=company)


@router.get(
    "/me/completion",
    response_model=CompanyCompletionResponse,
    summary="Get company profile completion",
    description="Calculate the profile completeness score (0-100%) and missing sections for current company.",
)
def get_my_company_completion(
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyCompletionResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can check company profile completion.",
        )

    if not current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No company associated with current recruiter profile.",
        )

    company = company_service.get_by_id(db, company_id=current_user.company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated company was not found.",
        )

    return company_service.calculate_completion(company=company)


@router.put(
    "/me",
    response_model=CompanyResponse,
    summary="Update current recruiter company",
    description="Update the corporate profile of the authenticated recruiter's affiliated company.",
)
def update_my_company(
    company_in: CompanyUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can update company profiles.",
        )

    if not current_user.company_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No company associated with current recruiter profile.",
        )

    company = company_service.get_by_id(db, company_id=current_user.company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated company was not found.",
        )

    updated = company_service.update(db, company=company, company_in=company_in)
    return CompanyResponse.model_validate(updated)


@router.patch(
    "/me",
    response_model=CompanyResponse,
    summary="Partial update current recruiter company",
    description="Partially update fields of the authenticated recruiter's affiliated company.",
)
def patch_my_company(
    company_in: CompanyUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyResponse:
    return update_my_company(company_in=company_in, current_user=current_user, db=db)


# ==============================================================================
# General Company Management Endpoints
# ==============================================================================

@router.post(
    "",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create company",
    description="Register a new employer profile. Authenticated recruiters will automatically be linked.",
)
def create_company(
    company_in: CompanyCreate,
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyResponse:
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only recruiters or administrators can register companies.",
        )

    company = company_service.create(db, company_in=company_in, creator_user=current_user)
    return CompanyResponse.model_validate(company)


@router.get(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Get company by ID",
    description="Retrieve public company details by unique identifier.",
)
def get_company(company_id: int, db: DbSession) -> CompanyResponse:
    company = company_service.get_by_id(db, company_id=company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with ID {company_id} not found.",
        )
    return CompanyResponse.model_validate(company)


@router.put(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Update company",
    description="Update an existing company profile by ID.",
)
def update_company(
    company_id: int,
    company_in: CompanyUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyResponse:
    company = company_service.get_by_id(db, company_id=company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with ID {company_id} not found.",
        )
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update company.",
        )
    if current_user.role == UserRole.RECRUITER and current_user.company_id != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update details of another company.",
        )
    updated = company_service.update(db, company=company, company_in=company_in)
    return CompanyResponse.model_validate(updated)


@router.patch(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Partial update company",
    description="Partially update an existing company profile by ID.",
)
def patch_company(
    company_id: int,
    company_in: CompanyUpdate,
    current_user: ActiveUser,
    db: DbSession,
) -> CompanyResponse:
    return update_company(
        company_id=company_id, company_in=company_in, current_user=current_user, db=db
    )


@router.delete(
    "/{company_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete company",
    description="Delete a company and cascade associated jobs/internships.",
)
def delete_company(
    company_id: int,
    current_user: ActiveUser,
    db: DbSession,
) -> Response:
    company = company_service.get_by_id(db, company_id=company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with ID {company_id} not found.",
        )
    if current_user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete company.",
        )
    if current_user.role == UserRole.RECRUITER and current_user.company_id != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete another company.",
        )
    company_service.delete(db, company=company)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
