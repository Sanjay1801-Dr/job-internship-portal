import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.application import Application, ApplicationStatus
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.user import User, UserRole


@pytest.fixture(scope="function")
def app_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(app_db: Session):
    def override_get_db():
        try:
            yield app_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


def make_user(
    db: Session,
    email: str,
    role: UserRole = UserRole.JOB_SEEKER,
    company_id: int = None,
    full_name: str = "Test User",
) -> User:
    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password("SecurePassword123!"),
        role=role,
        company_id=company_id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_headers(user: User) -> dict:
    token = create_access_token(
        subject=user.id, role=user.role.value, email=user.email
    )
    return {"Authorization": f"Bearer {token}"}


def make_company(db: Session, name: str) -> Company:
    company = Company(name=name, location="San Francisco, CA", is_active=True)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def make_job(
    db: Session,
    company_id: int,
    title: str = "Backend Engineer",
    is_active: bool = True,
    is_published: bool = True,
    deadline: datetime = None,
) -> Job:
    job = Job(
        company_id=company_id,
        title=title,
        description="Build robust FastAPI backend services.",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="MID",
        salary_min=100000,
        salary_max=140000,
        is_active=is_active,
        is_published=is_published,
        application_deadline=deadline,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def make_internship(
    db: Session,
    company_id: int,
    title: str = "Frontend Intern",
    is_active: bool = True,
    is_published: bool = True,
    deadline: datetime = None,
) -> Internship:
    internship = Internship(
        company_id=company_id,
        title=title,
        description="Hands-on modern React web application development.",
        location="San Francisco, CA",
        duration="3 Months",
        stipend="$4000/month",
        stipend_min=4000,
        stipend_max=4000,
        internship_type="SUMMER",
        is_active=is_active,
        is_published=is_published,
        application_deadline=deadline,
    )
    db.add(internship)
    db.commit()
    db.refresh(internship)
    return internship


# ==============================================================================
# 1. APPLICATION CREATION TESTS
# ==============================================================================

def test_jobseeker_can_apply_to_published_active_job(client: TestClient, app_db: Session):
    """Test 1: Jobseeker can apply to published active job."""
    company = make_company(app_db, "TechCorp")
    job = make_job(app_db, company.id)
    jobseeker = make_user(app_db, "candidate1@example.com", UserRole.JOB_SEEKER, full_name="Candidate One")

    response = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={"cover_letter": "I am passionate about FastAPI and scalable web services."},
        headers=auth_headers(jobseeker),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["job_id"] == job.id
    assert data["internship_id"] is None
    assert data["status"] == "SUBMITTED"
    assert data["cover_letter"] == "I am passionate about FastAPI and scalable web services."
    assert data["applicant"]["full_name"] == "Candidate One"
    assert data["posting"]["title"] == "Backend Engineer"
    assert data["posting"]["company_name"] == "TechCorp"


def test_jobseeker_can_apply_to_published_active_internship(client: TestClient, app_db: Session):
    """Test 2: Jobseeker can apply to published active internship."""
    company = make_company(app_db, "TechCorp")
    internship = make_internship(app_db, company.id)
    jobseeker = make_user(app_db, "student1@example.com", UserRole.JOB_SEEKER, full_name="Student One")

    response = client.post(
        f"/api/v1/applications/internships/{internship.id}",
        json={"cover_letter": "Excited to join the summer cohort!"},
        headers=auth_headers(jobseeker),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["internship_id"] == internship.id
    assert data["job_id"] is None
    assert data["status"] == "SUBMITTED"
    assert data["posting"]["title"] == "Frontend Intern"
    assert data["posting"]["application_type"] == "INTERNSHIP"


def test_unauthenticated_application_rejected(client: TestClient, app_db: Session):
    """Test 3: Unauthenticated application rejected with 401."""
    company = make_company(app_db, "TechCorp")
    job = make_job(app_db, company.id)

    response = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={"cover_letter": "Applying without token"},
    )
    assert response.status_code == 401


def test_recruiter_and_admin_cannot_apply(client: TestClient, app_db: Session):
    """Tests 4 & 5: Recruiters and admins cannot apply to jobs/internships."""
    company = make_company(app_db, "TechCorp")
    job = make_job(app_db, company.id)
    recruiter = make_user(app_db, "recruiter@techcorp.com", UserRole.RECRUITER, company.id)
    admin = make_user(app_db, "admin@portal.com", UserRole.ADMIN)

    # Recruiter attempt
    resp_recruiter = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(recruiter),
    )
    assert resp_recruiter.status_code == 403
    assert "Only job seekers" in resp_recruiter.json()["detail"]

    # Admin attempt
    resp_admin = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(admin),
    )
    assert resp_admin.status_code == 403


def test_draft_or_inactive_job_rejects_application(client: TestClient, app_db: Session):
    """Tests 6 & 7: Draft or inactive job rejects application with 404."""
    company = make_company(app_db, "TechCorp")
    jobseeker = make_user(app_db, "jobseeker@example.com", UserRole.JOB_SEEKER)

    # Draft job
    draft_job = make_job(app_db, company.id, title="Draft Job", is_published=False)
    resp_draft = client.post(
        f"/api/v1/applications/jobs/{draft_job.id}",
        json={},
        headers=auth_headers(jobseeker),
    )
    assert resp_draft.status_code == 404

    # Inactive job
    inactive_job = make_job(app_db, company.id, title="Closed Job", is_active=False)
    resp_inactive = client.post(
        f"/api/v1/applications/jobs/{inactive_job.id}",
        json={},
        headers=auth_headers(jobseeker),
    )
    assert resp_inactive.status_code == 404


def test_draft_or_inactive_internship_rejects_application(client: TestClient, app_db: Session):
    """Tests 8 & 9: Unpublished or inactive internship rejects application with 404."""
    company = make_company(app_db, "TechCorp")
    jobseeker = make_user(app_db, "student@example.com", UserRole.JOB_SEEKER)

    # Unpublished internship
    draft_intern = make_internship(app_db, company.id, is_published=False)
    resp_draft = client.post(
        f"/api/v1/applications/internships/{draft_intern.id}",
        json={},
        headers=auth_headers(jobseeker),
    )
    assert resp_draft.status_code == 404

    # Inactive internship
    inactive_intern = make_internship(app_db, company.id, is_active=False)
    resp_inactive = client.post(
        f"/api/v1/applications/internships/{inactive_intern.id}",
        json={},
        headers=auth_headers(jobseeker),
    )
    assert resp_inactive.status_code == 404


def test_expired_deadline_rejects_application(client: TestClient, app_db: Session):
    """Tests 10 & 11: Expired job and internship deadlines reject applications with 400."""
    company = make_company(app_db, "TechCorp")
    jobseeker = make_user(app_db, "candidate_late@example.com", UserRole.JOB_SEEKER)

    past_date = datetime.now(timezone.utc) - timedelta(days=2)
    expired_job = make_job(app_db, company.id, title="Expired Job", deadline=past_date)
    expired_internship = make_internship(app_db, company.id, title="Expired Internship", deadline=past_date)

    # Expired Job
    resp_job = client.post(
        f"/api/v1/applications/jobs/{expired_job.id}",
        json={},
        headers=auth_headers(jobseeker),
    )
    assert resp_job.status_code == 400
    assert "deadline" in resp_job.json()["detail"].lower()

    # Expired Internship
    resp_intern = client.post(
        f"/api/v1/applications/internships/{expired_internship.id}",
        json={},
        headers=auth_headers(jobseeker),
    )
    assert resp_intern.status_code == 400
    assert "deadline" in resp_intern.json()["detail"].lower()


# ==============================================================================
# 2. DUPLICATE PREVENTION TESTS
# ==============================================================================

def test_duplicate_applications_rejected_and_multi_user_allowed(client: TestClient, app_db: Session):
    """Tests 12, 13 & 14: Duplicate applications rejected with 409; different users allowed."""
    company = make_company(app_db, "TechCorp")
    job = make_job(app_db, company.id)
    internship = make_internship(app_db, company.id)

    user1 = make_user(app_db, "applicant_a@example.com", UserRole.JOB_SEEKER)
    user2 = make_user(app_db, "applicant_b@example.com", UserRole.JOB_SEEKER)

    # User 1 applies to job
    r1 = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(user1))
    assert r1.status_code == 201

    # User 1 duplicate to same job -> 409
    r1_dup = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(user1))
    assert r1_dup.status_code == 409
    assert "already submitted" in r1_dup.json()["detail"].lower()

    # User 1 applies to internship
    r1_intern = client.post(f"/api/v1/applications/internships/{internship.id}", json={}, headers=auth_headers(user1))
    assert r1_intern.status_code == 201

    # User 1 duplicate to same internship -> 409
    r1_intern_dup = client.post(f"/api/v1/applications/internships/{internship.id}", json={}, headers=auth_headers(user1))
    assert r1_intern_dup.status_code == 409

    # User 2 applies to SAME job -> 201 Allowed
    r2 = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(user2))
    assert r2.status_code == 201


# ==============================================================================
# 3. OWNERSHIP AND ACCESS CONTROL TESTS
# ==============================================================================

def test_jobseeker_view_and_withdraw_application_ownership(client: TestClient, app_db: Session):
    """Tests 15, 16, 17, 18: Jobseeker can view/withdraw own app; cannot view/withdraw others."""
    company = make_company(app_db, "TechCorp")
    job = make_job(app_db, company.id)

    alice = make_user(app_db, "alice@example.com", UserRole.JOB_SEEKER, full_name="Alice Candidate")
    bob = make_user(app_db, "bob@example.com", UserRole.JOB_SEEKER, full_name="Bob Candidate")

    # Alice applies
    resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={"cover_letter": "Alice cover letter"}, headers=auth_headers(alice))
    app_id = resp.json()["id"]

    # Alice views own application list
    my_apps = client.get("/api/v1/applications/me", headers=auth_headers(alice))
    assert my_apps.status_code == 200
    assert my_apps.json()["total"] == 1
    assert my_apps.json()["items"][0]["id"] == app_id

    # Alice checks check-applied helper
    check_resp = client.get(f"/api/v1/applications/check?job_id={job.id}", headers=auth_headers(alice))
    assert check_resp.status_code == 200
    assert check_resp.json()["has_applied"] is True

    # Alice views own application details
    detail_resp = client.get(f"/api/v1/applications/{app_id}", headers=auth_headers(alice))
    assert detail_resp.status_code == 200
    assert detail_resp.json()["id"] == app_id

    # Bob attempts to view Alice's application -> 403 Forbidden
    bob_view = client.get(f"/api/v1/applications/{app_id}", headers=auth_headers(bob))
    assert bob_view.status_code == 403

    # Bob attempts to withdraw Alice's application -> 403 Forbidden
    bob_withdraw = client.post(f"/api/v1/applications/{app_id}/withdraw", headers=auth_headers(bob))
    assert bob_withdraw.status_code == 403

    # Alice withdraws own application -> 200
    alice_withdraw = client.post(f"/api/v1/applications/{app_id}/withdraw", headers=auth_headers(alice))
    assert alice_withdraw.status_code == 200
    assert alice_withdraw.json()["status"] == "WITHDRAWN"
    assert alice_withdraw.json()["withdrawn_at"] is not None

    # Alice cannot withdraw already withdrawn application -> 400
    alice_withdraw_again = client.post(f"/api/v1/applications/{app_id}/withdraw", headers=auth_headers(alice))
    assert alice_withdraw_again.status_code == 400


def test_recruiter_company_applications_and_ownership(client: TestClient, app_db: Session):
    """Tests 19, 20, 21, 22: Recruiter can view own company applications, cannot view foreign company applications."""
    company_a = make_company(app_db, "Company Alpha")
    company_b = make_company(app_db, "Company Beta")

    recruiter_a = make_user(app_db, "recruiter_a@alpha.com", UserRole.RECRUITER, company_id=company_a.id)
    recruiter_b = make_user(app_db, "recruiter_b@beta.com", UserRole.RECRUITER, company_id=company_b.id)
    candidate = make_user(app_db, "applicant_ab@example.com", UserRole.JOB_SEEKER)

    job_a = make_job(app_db, company_a.id, title="Alpha Engineer")
    job_b = make_job(app_db, company_b.id, title="Beta Designer")

    # Candidate applies to both
    resp_a = client.post(f"/api/v1/applications/jobs/{job_a.id}", json={}, headers=auth_headers(candidate))
    resp_b = client.post(f"/api/v1/applications/jobs/{job_b.id}", json={}, headers=auth_headers(candidate))
    app_a_id = resp_a.json()["id"]
    app_b_id = resp_b.json()["id"]

    # Recruiter A lists company applications -> only contains job_a
    list_a = client.get("/api/v1/applications/company", headers=auth_headers(recruiter_a))
    assert list_a.status_code == 200
    assert list_a.json()["total"] == 1
    assert list_a.json()["items"][0]["id"] == app_a_id

    # Recruiter A views own company application detail -> 200
    detail_a = client.get(f"/api/v1/applications/{app_a_id}", headers=auth_headers(recruiter_a))
    assert detail_a.status_code == 200
    assert detail_a.json()["id"] == app_a_id

    # Recruiter A attempts to view Company B application detail -> 403 Forbidden
    detail_foreign = client.get(f"/api/v1/applications/{app_b_id}", headers=auth_headers(recruiter_a))
    assert detail_foreign.status_code == 403

    # Recruiter B attempts to view Company A application detail -> 403 Forbidden
    detail_foreign_b = client.get(f"/api/v1/applications/{app_a_id}", headers=auth_headers(recruiter_b))
    assert detail_foreign_b.status_code == 403


# ==============================================================================
# 4. STATUS LIFECYCLE AND TRANSITIONS
# ==============================================================================

def test_status_lifecycle_and_transition_rules(client: TestClient, app_db: Session):
    """Tests 23, 24, 25, 26, 27, 28: Status starts SUBMITTED, recruiter updates, invalid transitions rejected."""
    company = make_company(app_db, "Acme Inc")
    foreign_company = make_company(app_db, "Foreign Inc")

    recruiter = make_user(app_db, "recruiter@acme.com", UserRole.RECRUITER, company_id=company.id)
    foreign_recruiter = make_user(app_db, "recruiter@foreign.com", UserRole.RECRUITER, company_id=foreign_company.id)
    candidate = make_user(app_db, "candidate_life@example.com", UserRole.JOB_SEEKER)

    job = make_job(app_db, company.id)

    # Application starts SUBMITTED
    create_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    assert create_resp.status_code == 201
    assert create_resp.json()["status"] == "SUBMITTED"
    app_id = create_resp.json()["id"]

    # Foreign recruiter cannot update status -> 403
    foreign_patch = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(foreign_recruiter),
    )
    assert foreign_patch.status_code == 403

    # Candidate cannot update status via recruiter endpoint -> 403
    jobseeker_patch = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(candidate),
    )
    assert jobseeker_patch.status_code == 403

    # Invalid status string rejected -> 422
    invalid_patch = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "HIRED_IMMEDIATELY"},
        headers=auth_headers(recruiter),
    )
    assert invalid_patch.status_code == 422

    # Valid transition: SUBMITTED -> UNDER_REVIEW
    patch1 = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter),
    )
    assert patch1.status_code == 200
    assert patch1.json()["status"] == "UNDER_REVIEW"

    # Valid transition: UNDER_REVIEW -> SHORTLISTED
    patch2 = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "SHORTLISTED"},
        headers=auth_headers(recruiter),
    )
    assert patch2.status_code == 200
    assert patch2.json()["status"] == "SHORTLISTED"

    # Valid transition: SHORTLISTED -> REJECTED
    patch3 = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "REJECTED"},
        headers=auth_headers(recruiter),
    )
    assert patch3.status_code == 200
    assert patch3.json()["status"] == "REJECTED"

    # Invalid transition from REJECTED to INTERVIEW -> 400
    invalid_trans = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "INTERVIEW"},
        headers=auth_headers(recruiter),
    )
    assert invalid_trans.status_code == 400


# ==============================================================================
# 5. VALIDATION RULES
# ==============================================================================

def test_application_validation_and_payload_rules(client: TestClient, app_db: Session):
    """Tests 29 & 30: Cover letter max length (422) and invalid application payload (422)."""
    company = make_company(app_db, "TechCorp")
    job = make_job(app_db, company.id)
    candidate = make_user(app_db, "validator@example.com", UserRole.JOB_SEEKER)

    # Cover letter > 10,000 characters rejected with 422
    oversized_letter = "A" * 10001
    oversized_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={"cover_letter": oversized_letter},
        headers=auth_headers(candidate),
    )
    assert oversized_resp.status_code == 422

    # Negative page in get applications rejected with 422
    invalid_page = client.get(
        "/api/v1/applications/me?page=0",
        headers=auth_headers(candidate),
    )
    assert invalid_page.status_code == 422

    # Excessive page_size > 100 rejected with 422
    invalid_page_size = client.get(
        "/api/v1/applications/me?page_size=101",
        headers=auth_headers(candidate),
    )
    assert invalid_page_size.status_code == 422
