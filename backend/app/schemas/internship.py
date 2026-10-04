from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class InternshipBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10)
    location: str = Field(..., max_length=255)
    duration: str = Field(..., max_length=100)
    stipend: Optional[str] = Field(None, max_length=100)
    skills: Optional[List[str]] = None
    internship_type: str = Field(default="FULL_TIME", max_length=50)
    is_active: bool = True


class InternshipCreate(InternshipBase):
    company_id: int


class InternshipUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    location: Optional[str] = Field(None, max_length=255)
    duration: Optional[str] = Field(None, max_length=100)
    stipend: Optional[str] = Field(None, max_length=100)
    skills: Optional[List[str]] = None
    internship_type: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None


class InternshipResponse(InternshipBase):
    id: int
    company_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Backwards compatibility alias
InternshipRead = InternshipResponse
