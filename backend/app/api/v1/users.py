from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user, require_admin
from app.database.session import get_db
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["Users"])

DbSession = Annotated[Session, Depends(get_db)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]
AdminUser = Annotated[User, Depends(require_admin)]


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="List users (Admin only)",
    description="Retrieve paginated list of user accounts. Restricted to administrators.",
)
def list_users(
    db: DbSession,
    current_user: AdminUser,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[UserResponse]:
    items, total = user_service.get_multi(db, page=page, page_size=page_size)
    return PaginatedResponse.create(
        items=[UserResponse.model_validate(u) for u in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve detailed user profile information by unique identifier (Requires authentication).",
)
def get_user(
    user_id: int,
    db: DbSession,
    current_user: ActiveUser,
) -> UserResponse:
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view another user's account details.",
        )
    user = user_service.get_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found.",
        )
    return UserResponse.model_validate(user)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Provision user account (Admin only)",
    description="Administratively provision a new user profile. Public registration is available at /api/v1/auth/register.",
)
def create_user(
    user_in: UserCreate,
    db: DbSession,
    current_user: AdminUser,
) -> UserResponse:
    user = user_service.create(db, user_in=user_in)
    return UserResponse.model_validate(user)

