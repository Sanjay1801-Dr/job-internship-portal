import pytest
from pydantic import ValidationError
from app.schemas import (
    UserCreate,
    UserRole,
    CompanyCreate,
    JobCreate,
    InternshipCreate,
    ApplicationCreate,
    ResumeCreate,
    SavedJobCreate,
)


def test_user_schema_validation():
    """Verify UserCreate schema validation rules."""
    valid_user = UserCreate(
        full_name="Alice Smith",
        email="alice.smith@example.com",
        password="SecurePassword123!",
        role=UserRole.JOB_SEEKER,
    )
    assert valid_user.email == "alice.smith@example.com"

    # Invalid email check
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="Alice Smith",
            email="invalid-email-format",
            password="SecurePassword123!",
        )


def test_application_schema_exclusive_target():
    """Verify ApplicationCreate enforces single-target constraint (job XOR internship)."""
    # Valid: targeting only job
    app_job = ApplicationCreate(job_id=1, internship_id=None)
    assert app_job.job_id == 1

    # Valid: targeting only internship
    app_intern = ApplicationCreate(job_id=None, internship_id=2)
    assert app_intern.internship_id == 2

    # Invalid: targeting neither
    with pytest.raises(ValidationError):
        ApplicationCreate(job_id=None, internship_id=None)

    # Invalid: targeting both
    with pytest.raises(ValidationError):
        ApplicationCreate(job_id=1, internship_id=2)


def test_company_schema_validation():
    """Verify CompanyCreate schema."""
    company = CompanyCreate(
        name="Apex Cloud Systems",
        website="https://apexcloud.io",
        industry="Cloud Infrastructure",
    )
    assert company.name == "Apex Cloud Systems"


def test_job_and_internship_schemas():
    """Verify JobCreate and InternshipCreate schemas."""
    job = JobCreate(
        company_id=1,
        title="Backend Software Engineer",
        description="FastAPI, PostgreSQL and distributed systems architecture.",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="MID",
        salary_min=110000.0,
        salary_max=145000.0,
        skills=["Python", "FastAPI", "PostgreSQL"],
    )
    assert job.company_id == 1
    assert job.title == "Backend Software Engineer"

    internship = InternshipCreate(
        company_id=1,
        title="Data Science Intern",
        description="Exploratory data analysis and ML model training.",
        location="Boston, MA",
        duration="12 Weeks",
        stipend="$40/hr",
        internship_type="HYBRID",
    )
    assert internship.duration == "12 Weeks"
