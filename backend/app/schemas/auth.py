from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.models.user import UserRole
from app.schemas.user import UserResponse


class UserRegister(BaseModel):
    """
    Candidate and recruiter registration request schema.
    """
    full_name: str = Field(..., min_length=2, max_length=255, description="Full name of user")
    email: EmailStr = Field(..., description="Valid unique email address")
    password: str = Field(..., min_length=8, max_length=128, description="Account password (min 8 chars)")
    role: Optional[UserRole] = Field(default=UserRole.JOB_SEEKER, description="Account role (JOB_SEEKER or RECRUITER)")
    phone: Optional[str] = Field(None, max_length=50, description="Optional contact number")
    company_id: Optional[int] = Field(None, description="Optional company ID for RECRUITER role")

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not v or len(v.strip()) < 8:
            raise ValueError("Password must be at least 8 characters long and cannot consist solely of whitespace.")
        return v

    @field_validator("role")
    @classmethod
    def reject_admin_self_registration(cls, v: Optional[UserRole]) -> Optional[UserRole]:
        if v == UserRole.ADMIN:
            raise ValueError("Self-registration as ADMIN is not permitted.")
        return v


class LoginRequest(BaseModel):
    """
    Authentication login request payload.
    """
    email: EmailStr
    password: str = Field(..., min_length=1, description="Account password")


class TokenResponse(BaseModel):
    """
    JWT Access Token response payload.
    """
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class RefreshTokenRequest(BaseModel):
    """
    Refresh token request payload.
    """
    refresh_token: str


class MessageResponse(BaseModel):
    """
    Generic message response.
    """
    message: str
