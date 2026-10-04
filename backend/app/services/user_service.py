from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.user import User
from app.schemas.user import UserCreate


class UserService:
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.get(User, user_id)

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        stmt = select(User).where(func.lower(User.email) == email.lower())
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_multi(db: Session, page: int = 1, page_size: int = 10) -> Tuple[List[User], int]:
        count_stmt = select(func.count(User.id))
        total = db.execute(count_stmt).scalar() or 0

        offset = (page - 1) * page_size
        stmt = (
            select(User)
            .order_by(User.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def create(db: Session, user_in: UserCreate) -> User:
        # Check duplicate email
        existing_user = UserService.get_by_email(db, user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A user with email '{user_in.email}' already exists.",
            )

        # Validate company affiliation if provided
        if user_in.company_id is not None:
            company = db.get(Company, user_in.company_id)
            if not company:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Company with id {user_in.company_id} does not exist.",
                )

        # Password handling note: Full password hashing/auth will be implemented in Phase 4.
        # We never store plain-text passwords.
        secure_placeholder_hash = "UNSET_PHASE_4_AUTH"

        user = User(
            full_name=user_in.full_name,
            email=user_in.email,
            password_hash=secure_placeholder_hash,
            role=user_in.role,
            phone=user_in.phone,
            profile_image=user_in.profile_image,
            company_id=user_in.company_id,
            is_active=True,
            is_verified=False,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


user_service = UserService()
