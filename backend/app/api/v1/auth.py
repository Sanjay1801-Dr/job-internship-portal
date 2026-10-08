from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.core.rate_limiter import rate_limit_login, rate_limit_register
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    RefreshTokenRequest,
    TokenResponse,
    UserRegister,
)
from app.schemas.user import UserResponse
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_register)],
    summary="Register new user",
    description="Register as a JOB_SEEKER or RECRUITER with secure Argon2 password hashing.",
)
def register(register_in: UserRegister, db: DbSession) -> UserResponse:
    user = auth_service.register(db, register_in=register_in)
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_login)],
    summary="User login",
    description="Authenticate with email and password to receive a JWT access token.",
)
def login(login_in: LoginRequest, db: DbSession) -> TokenResponse:
    return auth_service.authenticate(db, login_in=login_in)


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Retrieve the profile of the currently authenticated user.",
)
def get_me(current_user: Annotated[User, Depends(get_current_active_user)]) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh access token",
    description="Provide an existing valid token to obtain a fresh access token.",
)
def refresh_token(
    refresh_in: RefreshTokenRequest,
    db: DbSession,
) -> TokenResponse:
    return auth_service.refresh(db, token_str=refresh_in.refresh_token)


@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout user",
    description="Client instruction to discard stored authentication tokens.",
)
def logout() -> MessageResponse:
    return MessageResponse(
        message="Logged out successfully. Please remove stored client tokens."
    )
