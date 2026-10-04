from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.company import Company
from app.models.user import User, UserRole
from app.schemas.auth import LoginRequest, TokenResponse, UserRegister
from app.schemas.user import UserResponse


class AuthService:
    @staticmethod
    def register(db: Session, register_in: UserRegister) -> User:
        # Check duplicate email
        stmt = select(User).where(func.lower(User.email) == register_in.email.lower())
        existing = db.execute(stmt).scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A user with email '{register_in.email}' already exists.",
            )

        # Validate company affiliation if registering as RECRUITER
        if register_in.role == UserRole.RECRUITER and register_in.company_id is not None:
            company = db.get(Company, register_in.company_id)
            if not company:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Company with id {register_in.company_id} does not exist.",
                )

        # Hash password securely with Argon2id
        password_hash = hash_password(register_in.password)

        user = User(
            full_name=register_in.full_name,
            email=register_in.email.lower(),
            password_hash=password_hash,
            role=register_in.role or UserRole.JOB_SEEKER,
            phone=register_in.phone,
            company_id=register_in.company_id,
            is_active=True,
            is_verified=False,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db: Session, login_in: LoginRequest) -> TokenResponse:
        # Find user by email
        stmt = select(User).where(func.lower(User.email) == login_in.email.lower())
        user = db.execute(stmt).scalar_one_or_none()

        # Generic 401 error prevents account enumeration
        if not user or not verify_password(login_in.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Check account active state
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is deactivated.",
            )

        access_token = create_access_token(
            subject=user.id,
            role=user.role.value,
            email=user.email,
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    @staticmethod
    def refresh(db: Session, token_str: str) -> TokenResponse:
        try:
            payload = decode_token(token_str)
            user_id = int(payload.get("sub"))
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token for refresh.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = db.get(User, user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User no longer active or valid.",
            )

        new_access_token = create_access_token(
            subject=user.id,
            role=user.role.value,
            email=user.email,
        )

        return TokenResponse(
            access_token=new_access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )


auth_service = AuthService()
