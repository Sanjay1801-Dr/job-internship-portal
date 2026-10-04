from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ResumeBase(BaseModel):
    file_name: str = Field(..., min_length=1, max_length=255)
    file_url: str = Field(..., min_length=1, max_length=1024)
    file_type: str = Field(default="application/pdf", max_length=100)
    is_primary: bool = False


class ResumeCreate(ResumeBase):
    pass


class ResumeUpdate(BaseModel):
    file_name: Optional[str] = Field(None, min_length=1, max_length=255)
    file_url: Optional[str] = Field(None, min_length=1, max_length=1024)
    file_type: Optional[str] = Field(None, max_length=100)
    is_primary: Optional[bool] = None


class ResumeRead(ResumeBase):
    id: int
    user_id: int
    uploaded_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
