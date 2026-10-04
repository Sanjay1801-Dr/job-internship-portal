from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["Users"])

DbSession = Annotated[Session, Depends(get_db)]


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="List users",
    description="Retrieve paginated list of user accounts.",
)
def list_users(
    db: DbSession,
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
    description="Retrieve detailed user profile information by unique identifier.",
)
def get_user(user_id: int, db: DbSession) -> UserResponse:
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
    summary="Create user account",
    description="Register a new user profile foundation (Password auth reserved for Phase 4).",
)
def create_user(user_in: UserCreate, db: DbSession) -> UserResponse:
    user = user_service.create(db, user_in=user_in)
    return UserResponse.model_validate(user)
