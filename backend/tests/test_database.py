import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine, select, event, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models import (
    User,
    UserRole,
    Company,
    Job,
    Internship,
    Resume,
    SavedJob,
    Application,
    ApplicationStatus,
)


@pytest.fixture(scope="function")
def test_db():
    """
    Isolated in-memory test database fixture with foreign key enforcement enabled.
    Ensures tests are fast, clean, and never touch or corrupt development data.
    """
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Enable SQLite foreign key enforcement
    @event.listens_for(test_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Create all tables defined in Base.metadata
    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
        expire_on_commit=False,
    )

    db: Session = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


def test_db_connection(test_db: Session):
    """Verify database connection can execute basic queries."""
    result = test_db.execute(text("SELECT 1")).scalar()
    assert result == 1


def test_user_creation(test_db: Session):
    """Verify User model creation with default attributes and role mapping."""
    user = User(
        full_name="Jane Doe",
        email="jane.doe@example.com",
        password_hash="mock_hashed_secret",
        role=UserRole.JOB_SEEKER,
        phone="+1234567890",
        is_active=True,
        is_verified=False,
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    assert user.id is not None
    assert user.email == "jane.doe@example.com"
    assert user.role == UserRole.JOB_SEEKER
    assert user.is_active is True
    assert user.is_verified is False
    assert user.created_at is not None
    assert user.updated_at is not None


def test_unique_email_constraint(test_db: Session):
    """Verify that duplicate user emails violate uniqueness constraint."""
    user1 = User(
        full_name="User One",
        email="duplicate@example.com",
        password_hash="hash1",
        role=UserRole.JOB_SEEKER,
    )
    test_db.add(user1)
    test_db.commit()

    user2 = User(
        full_name="User Two",
        email="duplicate@example.com",
        password_hash="hash2",
        role=UserRole.RECRUITER,
    )
    test_db.add(user2)
    with pytest.raises(IntegrityError):
        test_db.commit()
    test_db.rollback()


def test_company_creation(test_db: Session):
    """Verify Company model creation and fields."""
    company = Company(
        name="Acme Corporation",
        description="Pioneering modern enterprise technology.",
        website="https://acme.example.com",
        industry="Enterprise Software",
        company_size="500-1000",
        location="San Francisco, CA",
    )
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)

    assert company.id is not None
    assert company.name == "Acme Corporation"
    assert company.industry == "Enterprise Software"


def test_job_company_relationship(test_db: Session):
    """Verify bidirectional Job -> Company relationship and cascade."""
    company = Company(
        name="TechCorp Labs",
        website="https://techcorp.example.com",
    )
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)

    job = Job(
        company_id=company.id,
        title="Full-Stack Engineer",
        description="Design and maintain distributed web applications.",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="MID",
        salary_min=120000.0,
        salary_max=160000.0,
        skills=["Python", "FastAPI", "React"],
        is_active=True,
    )
    test_db.add(job)
    test_db.commit()
    test_db.refresh(job)

    assert job.id is not None
    assert job.company.name == "TechCorp Labs"
    assert len(company.jobs) == 1
    assert company.jobs[0].title == "Full-Stack Engineer"


def test_internship_company_relationship(test_db: Session):
    """Verify bidirectional Internship -> Company relationship."""
    company = Company(
        name="InnoVentures",
        location="New York, NY",
    )
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)

    internship = Internship(
        company_id=company.id,
        title="Software Engineering Intern",
        description="12-week summer internship program.",
        location="New York, NY",
        duration="12 Weeks",
        stipend="$45/hr",
        skills=["TypeScript", "React"],
        internship_type="HYBRID",
        is_active=True,
    )
    test_db.add(internship)
    test_db.commit()
    test_db.refresh(internship)

    assert internship.id is not None
    assert internship.company.name == "InnoVentures"
    assert len(company.internships) == 1
    assert company.internships[0].duration == "12 Weeks"


def test_application_relationships(test_db: Session):
    """Verify Application model linking User, Job, and Resume."""
    user = User(
        full_name="Candidate John",
        email="john.applicant@example.com",
        password_hash="secret_hash",
        role=UserRole.JOB_SEEKER,
    )
    company = Company(name="Future Tech")
    test_db.add_all([user, company])
    test_db.commit()

    job = Job(
        company_id=company.id,
        title="Backend Developer",
        description="FastAPI service architect.",
        location="Austin, TX",
    )
    resume = Resume(
        user_id=user.id,
        file_name="john_resume_2026.pdf",
        file_url="https://storage.example.com/resumes/john.pdf",
        file_type="application/pdf",
        is_primary=True,
    )
    test_db.add_all([job, resume])
    test_db.commit()

    application = Application(
        user_id=user.id,
        job_id=job.id,
        internship_id=None,
        resume_id=resume.id,
        status=ApplicationStatus.APPLIED,
    )
    test_db.add(application)
    test_db.commit()
    test_db.refresh(application)

    assert application.id is not None
    assert application.user.email == "john.applicant@example.com"
    assert application.job.title == "Backend Developer"
    assert application.resume.file_name == "john_resume_2026.pdf"
    assert application.status == ApplicationStatus.APPLIED


def test_saved_job_uniqueness_constraint(test_db: Session):
    """Verify that a user cannot bookmark/save the same job multiple times."""
    user = User(
        full_name="Alice Seeker",
        email="alice@example.com",
        password_hash="hash_pw",
        role=UserRole.JOB_SEEKER,
    )
    company = Company(name="Cloud Peak")
    test_db.add_all([user, company])
    test_db.commit()

    job = Job(
        company_id=company.id,
        title="DevOps Engineer",
        description="Kubernetes & CI/CD workflows.",
        location="Remote",
    )
    test_db.add(job)
    test_db.commit()

    saved1 = SavedJob(user_id=user.id, job_id=job.id)
    test_db.add(saved1)
    test_db.commit()

    # Attempt to duplicate the exact same bookmark
    saved2 = SavedJob(user_id=user.id, job_id=job.id)
    test_db.add(saved2)
    with pytest.raises(IntegrityError):
        test_db.commit()
    test_db.rollback()


def test_recruiter_company_relationship(test_db: Session):
    """Verify that a recruiter User can be linked to a Company."""
    company = Company(name="RecruitPro Agency")
    test_db.add(company)
    test_db.commit()

    recruiter = User(
        full_name="Sarah Recruiter",
        email="sarah@recruitpro.com",
        password_hash="recruiter_hash",
        role=UserRole.RECRUITER,
        company_id=company.id,
    )
    test_db.add(recruiter)
    test_db.commit()
    test_db.refresh(recruiter)

    assert recruiter.company is not None
    assert recruiter.company.name == "RecruitPro Agency"
    assert len(company.recruiters) == 1
    assert company.recruiters[0].full_name == "Sarah Recruiter"
