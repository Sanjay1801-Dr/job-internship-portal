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
    is_active: bool = True
    company_id: Optional[int] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128, description="Raw password to be hashed in Phase 3")


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    profile_image: Optional[str] = Field(None, max_length=1024)
    is_active: Optional[bool] = None
    company_id: Optional[int] = None


class UserRead(UserBase):
    id: int
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
