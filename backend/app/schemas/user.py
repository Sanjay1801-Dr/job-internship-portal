from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models.user import UserRole


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=255)
    role: UserRole = UserRole.JOB_SEEKER
    phone: Optional[str] = Field(None, max_length=50)
    profile_image: Optional[str] = Field(None, max_length=1024)
    company_id: Optional[int] = None


class UserCreate(UserBase):
    password: Optional[str] = Field(
        None,
        min_length=8,
        max_length=128,
        description="Password reserved for Phase 4 authentication. Never stored in plain text."
    )


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    profile_image: Optional[str] = Field(None, max_length=1024)
    is_active: Optional[bool] = None
    company_id: Optional[int] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Alias for backwards compatibility with Phase 2 tests
UserRead = UserResponse
