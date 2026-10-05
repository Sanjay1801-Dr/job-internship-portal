from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, computed_field


class ResumeBase(BaseModel):
    original_filename: str = Field(..., min_length=1, max_length=255, description="Original uploaded filename")
    file_size: int = Field(default=0, ge=0, description="Size in bytes")
    mime_type: str = Field(default="application/pdf", max_length=100, description="MIME content type")
    file_extension: str = Field(default=".pdf", max_length=20, description="File extension with dot")
    is_default: bool = Field(default=False, description="Whether this resume is the user's default")

    # Legacy fields supported for backwards compatibility
    file_name: Optional[str] = Field(None, max_length=255)
    file_url: Optional[str] = Field(None, max_length=1024)
    file_type: Optional[str] = Field(None, max_length=100)
    is_primary: Optional[bool] = None


class ResumeCreate(BaseModel):
    # Backward-compatible creation schema
    file_name: Optional[str] = Field(None, min_length=1, max_length=255)
    original_filename: Optional[str] = Field(None, min_length=1, max_length=255)
    file_url: Optional[str] = Field(None, min_length=1, max_length=1024)
    file_type: Optional[str] = Field(default="application/pdf", max_length=100)
    mime_type: Optional[str] = Field(default="application/pdf", max_length=100)
    file_size: Optional[int] = Field(default=0, ge=0)
    file_extension: Optional[str] = Field(default=".pdf", max_length=20)
    is_primary: bool = False
    is_default: bool = False


class ResumeUpdate(BaseModel):
    original_filename: Optional[str] = Field(None, min_length=1, max_length=255)
    is_default: Optional[bool] = None
    # Legacy fields
    file_name: Optional[str] = Field(None, min_length=1, max_length=255)
    is_primary: Optional[bool] = None


class ResumeResponse(BaseModel):
    id: int
    user_id: int
    original_filename: str
    file_size: int
    mime_type: str
    file_extension: str
    is_default: bool
    created_at: datetime
    updated_at: datetime

    # Legacy / alias fields
    file_name: Optional[str] = None
    is_primary: Optional[bool] = None

    @computed_field
    def download_url(self) -> str:
        return f"/api/v1/resumes/{self.id}/download"

    model_config = ConfigDict(from_attributes=True)


class ResumeListItem(ResumeResponse):
    pass


class ResumeRead(ResumeResponse):
    # Backwards compatibility with Phase 2/3 ResumeRead
    file_url: Optional[str] = None
    file_type: Optional[str] = None
    uploaded_at: Optional[datetime] = None


class ResumeSummary(BaseModel):
    """Safe metadata schema for inclusion in application details."""
    id: int
    original_filename: str
    file_size: int
    mime_type: str
    file_extension: str
    is_default: bool
    created_at: datetime

    @computed_field
    def download_url(self) -> str:
        return f"/api/v1/resumes/{self.id}/download"

    model_config = ConfigDict(from_attributes=True)
