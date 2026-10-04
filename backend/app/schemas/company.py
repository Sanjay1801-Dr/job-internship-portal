import re
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.company import CompanySize

URL_REGEX = re.compile(
    r"^https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&\/=]*)$"
)
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

SIZE_MAPPING = {
    "1-10": CompanySize.STARTUP.value,
    "11-50": CompanySize.SMALL.value,
    "51-200": CompanySize.MEDIUM.value,
    "100-500": CompanySize.LARGE.value,
    "201-1000": CompanySize.LARGE.value,
    "500-1000": CompanySize.LARGE.value,
    "1000+": CompanySize.ENTERPRISE.value,
}


def validate_url(url: Optional[str], field_name: str) -> Optional[str]:
    if not url:
        return None
    url = url.strip()
    if not URL_REGEX.match(url):
        raise ValueError(f"Invalid {field_name} format. Must be a valid HTTP or HTTPS URL.")
    return url


def validate_company_size_val(size: Optional[str]) -> Optional[str]:
    if not size:
        return None
    val = size.strip()
    if val in SIZE_MAPPING:
        return SIZE_MAPPING[val]
    # Check if matches any valid enum value case-insensitively
    for member in CompanySize:
        if member.value.lower() == val.lower():
            return member.value
    raise ValueError(
        f"Invalid company_size '{val}'. Allowed values: {[s.value for s in CompanySize]} or common ranges (e.g. '1-10', '11-50', '51-200', '100-500', '1000+')."
    )


class CompanyBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255, description="Official company / brand name")
    legal_name: Optional[str] = Field(None, max_length=255, description="Registered legal corporate entity name")
    description: Optional[str] = Field(None, description="Detailed company overview, mission, and culture")
    website: Optional[str] = Field(None, max_length=500, description="Corporate website URL")
    industry: Optional[str] = Field(None, max_length=100, description="Primary business sector or industry")
    company_size: Optional[str] = Field(None, max_length=50, description="Employee count tier or range")
    founded_year: Optional[int] = Field(None, description="Year company was founded")

    # Location & Contact
    location: Optional[str] = Field(None, max_length=255, description="Display headquarters address or location")
    city: Optional[str] = Field(None, max_length=100, description="Headquarters city")
    state: Optional[str] = Field(None, max_length=100, description="State or province")
    country: Optional[str] = Field(None, max_length=100, description="Country of operations")
    email: Optional[str] = Field(None, max_length=255, description="Public corporate or recruiting email")
    phone: Optional[str] = Field(None, max_length=50, description="Corporate phone number")

    # Branding & Social Links
    logo_url: Optional[str] = Field(None, max_length=1024, description="Public URL to company logo")
    linkedin_url: Optional[str] = Field(None, max_length=500, description="LinkedIn company page URL")
    github_url: Optional[str] = Field(None, max_length=500, description="GitHub organization URL")
    twitter_url: Optional[str] = Field(None, max_length=500, description="Twitter / X profile URL")

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 2:
            raise ValueError("Company name must be at least 2 characters.")
        return stripped

    @field_validator("website")
    @classmethod
    def validate_website(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "website")

    @field_validator("logo_url")
    @classmethod
    def validate_logo_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "logo_url")

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "linkedin_url")

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "github_url")

    @field_validator("twitter_url")
    @classmethod
    def validate_twitter_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "twitter_url")

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return None
        cleaned = v.strip()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Invalid email format.")
        return cleaned

    @field_validator("founded_year")
    @classmethod
    def validate_founded_year(cls, v: Optional[int]) -> Optional[int]:
        if v is None:
            return None
        current_year = datetime.now().year
        if v < 1800 or v > current_year:
            raise ValueError(f"Founded year must be between 1800 and {current_year}.")
        return v

    @field_validator("company_size")
    @classmethod
    def validate_company_size(cls, v: Optional[str]) -> Optional[str]:
        return validate_company_size_val(v)


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    legal_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    website: Optional[str] = Field(None, max_length=500)
    industry: Optional[str] = Field(None, max_length=100)
    company_size: Optional[str] = Field(None, max_length=50)
    founded_year: Optional[int] = None

    location: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)

    logo_url: Optional[str] = Field(None, max_length=1024)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    twitter_url: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        stripped = v.strip()
        if len(stripped) < 2:
            raise ValueError("Company name must be at least 2 characters.")
        return stripped

    @field_validator("website")
    @classmethod
    def validate_website(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "website")

    @field_validator("logo_url")
    @classmethod
    def validate_logo_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "logo_url")

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "linkedin_url")

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "github_url")

    @field_validator("twitter_url")
    @classmethod
    def validate_twitter_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_url(v, "twitter_url")

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return None
        cleaned = v.strip()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Invalid email format.")
        return cleaned

    @field_validator("founded_year")
    @classmethod
    def validate_founded_year(cls, v: Optional[int]) -> Optional[int]:
        if v is None:
            return None
        current_year = datetime.now().year
        if v < 1800 or v > current_year:
            raise ValueError(f"Founded year must be between 1800 and {current_year}.")
        return v

    @field_validator("company_size")
    @classmethod
    def validate_company_size(cls, v: Optional[str]) -> Optional[str]:
        return validate_company_size_val(v)


class CompanyResponse(CompanyBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CompanyCompletionResponse(BaseModel):
    percentage: int = Field(..., ge=0, le=100, description="Calculated profile completion score 0-100")
    completed_sections: List[str] = Field(default_factory=list, description="Sections with completed data")
    missing_sections: List[str] = Field(default_factory=list, description="Sections missing required information")


class CompanySummaryResponse(BaseModel):
    id: int
    name: str
    is_active: bool
    profile_completion: CompanyCompletionResponse
    total_jobs: int = 0
    total_internships: int = 0
    total_recruiters: int = 0

    model_config = ConfigDict(from_attributes=True)


# Backwards compatibility alias
CompanyRead = CompanyResponse
