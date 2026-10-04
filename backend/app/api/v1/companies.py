from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.company import CompanyCreate, CompanyResponse, CompanyUpdate
from app.services.company_service import company_service

router = APIRouter(prefix="/companies", tags=["Companies"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]


@router.get(
    "",
    response_model=PaginatedResponse[CompanyResponse],
    summary="List companies",
    description="Retrieve paginated list of employer organizations.",
)
def list_companies(
    db: DbSession,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[CompanyResponse]:
    items, total = company_service.get_multi(db, page=page, page_size=page_size)
    return PaginatedResponse.create(
        items=[CompanyResponse.model_validate(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Get company by ID",
    description="Retrieve company details by unique identifier.",
)
def get_company(company_id: int, db: DbSession) -> CompanyResponse:
    company = company_service.get_by_id(db, company_id=company_id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with ID {company_id} not found.",
        )
    return CompanyResponse.model_validate(company)


@router.post(
    "",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create company",
    description="Register a new employer profile.",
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
    company = company_service.create(db, company_in=company_in)
    return CompanyResponse.model_validate(company)


@router.put(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Update company",
    description="Update an existing company profile.",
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

