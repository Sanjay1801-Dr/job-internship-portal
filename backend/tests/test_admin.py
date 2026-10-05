import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.application import Application, ApplicationStatus
from app.models.application_status_history import ApplicationStatusHistory
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.profile import JobseekerProfile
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
    is_active: bool = True,
) -> User:
    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password("SecurePassword123!"),
        role=role,
        company_id=company_id,
        is_active=is_active,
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


def make_company(db: Session, name: str, industry: str = "Technology", location: str = "San Francisco, CA") -> Company:
    company = Company(name=name, industry=industry, location=location, is_active=True)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def make_job(db: Session, company_id: int, title: str = "Backend Engineer", is_published: bool = True, is_active: bool = True) -> Job:
    job = Job(
        company_id=company_id,
        title=title,
        description="Engineering role description",
        location="Remote",
        employment_type="FULL_TIME",
        is_active=is_active,
        is_published=is_published,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def make_internship(db: Session, company_id: int, title: str = "Backend Intern", is_published: bool = True, is_active: bool = True) -> Internship:
    internship = Internship(
        company_id=company_id,
        title=title,
        description="Internship role description",
        location="Remote",
        duration="3 Months",
        internship_type="FULL_TIME",
        is_active=is_active,
        is_published=is_published,
    )
    db.add(internship)
    db.commit()
    db.refresh(internship)
    return internship


def make_application(
    db: Session,
    user_id: int,
    job_id: int = None,
    internship_id: int = None,
    status: ApplicationStatus = ApplicationStatus.SUBMITTED,
) -> Application:
    app = Application(
        user_id=user_id,
        job_id=job_id,
        internship_id=internship_id,
        status=status,
        cover_letter="Interested in this role.",
    )
    db.add(app)
    db.commit()
    db.refresh(app)

    history = ApplicationStatusHistory(
        application_id=app.id,
        old_status=None,
        new_status=status,
        changed_by_id=user_id,
        comment="Application submitted.",
    )
    db.add(history)
    db.commit()
    return app


# =============================================================================
# 1. Authorization Tests
# =============================================================================
def test_admin_authorization_success(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN, full_name="Admin")
    res = client.get("/api/v1/admin/dashboard/stats", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert "total_users" in data
    assert data["total_users"] == 1


def test_jobseeker_admin_access_forbidden(client: TestClient, app_db: Session):
    js = make_user(app_db, "seeker@portal.com", role=UserRole.JOB_SEEKER)
    res = client.get("/api/v1/admin/dashboard/stats", headers=auth_headers(js))
    assert res.status_code == 403
    assert "Operation not permitted" in res.json()["detail"]


def test_recruiter_admin_access_forbidden(client: TestClient, app_db: Session):
    rec = make_user(app_db, "recruiter@portal.com", role=UserRole.RECRUITER)
    res = client.get("/api/v1/admin/dashboard/stats", headers=auth_headers(rec))
    assert res.status_code == 403
    assert "Operation not permitted" in res.json()["detail"]


def test_unauthenticated_admin_access_unauthorized(client: TestClient):
    res = client.get("/api/v1/admin/dashboard/stats")
    assert res.status_code == 401


# =============================================================================
# 2. Dashboard Statistics & Recent Activity Tests
# =============================================================================
def test_dashboard_stats_accurate_aggregation(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    js1 = make_user(app_db, "candidate1@test.com", role=UserRole.JOB_SEEKER)
    js2 = make_user(app_db, "candidate2@test.com", role=UserRole.JOB_SEEKER)
    comp = make_company(app_db, "Stark Industries")
    rec = make_user(app_db, "recruiter@stark.com", role=UserRole.RECRUITER, company_id=comp.id)

    j1 = make_job(app_db, comp.id, "Robotics Engineer", is_published=True, is_active=True)
    j2 = make_job(app_db, comp.id, "Draft Engineer", is_published=False, is_active=False)
    i1 = make_internship(app_db, comp.id, "Robotics Intern", is_published=True, is_active=True)

    make_application(app_db, js1.id, job_id=j1.id, status=ApplicationStatus.SUBMITTED)
    make_application(app_db, js2.id, internship_id=i1.id, status=ApplicationStatus.SHORTLISTED)

    res = client.get("/api/v1/admin/dashboard/stats", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()

    assert data["total_users"] == 4  # admin, js1, js2, rec
    assert data["total_jobseekers"] == 2
    assert data["total_recruiters"] == 1
    assert data["total_companies"] == 1
    assert data["total_jobs"] == 2
    assert data["active_jobs"] == 1
    assert data["published_jobs"] == 1
    assert data["total_internships"] == 1
    assert data["active_internships"] == 1
    assert data["published_internships"] == 1
    assert data["total_applications"] == 2
    assert data["submitted_applications"] == 1
    assert data["shortlisted_applications"] == 1


def test_dashboard_stats_empty_database(client: TestClient, app_db: Session):
    admin = make_user(app_db, "only_admin@portal.com", role=UserRole.ADMIN)
    res = client.get("/api/v1/admin/dashboard/stats", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total_users"] == 1
    assert data["total_companies"] == 0
    assert data["total_jobs"] == 0
    assert data["total_applications"] == 0


def test_recent_activity_returns_categorized_items(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Wayne Enterprises")
    job = make_job(app_db, comp.id, "Security Lead")
    intern = make_internship(app_db, comp.id, "Security Intern")
    js = make_user(app_db, "bruce@candidate.com", role=UserRole.JOB_SEEKER)
    make_application(app_db, js.id, job_id=job.id)

    res = client.get("/api/v1/admin/dashboard/recent-activity", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()

    assert "users" in data
    assert "jobs" in data
    assert "internships" in data
    assert "applications" in data
    assert len(data["users"]) >= 2
    assert len(data["jobs"]) == 1
    assert len(data["internships"]) == 1
    assert len(data["applications"]) == 1
    assert data["applications"][0]["applicant_email"] == "bruce@candidate.com"


# =============================================================================
# 3. User Management Tests
# =============================================================================
def test_admin_list_users_pagination(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    for i in range(15):
        make_user(app_db, f"user{i}@test.com", role=UserRole.JOB_SEEKER, full_name=f"User {i}")

    res = client.get("/api/v1/admin/users?page=1&page_size=10", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 16  # admin + 15 users
    assert len(data["items"]) == 10
    assert data["total_pages"] == 2


def test_admin_list_users_search(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    make_user(app_db, "alice.smith@test.com", full_name="Alice Smith")
    make_user(app_db, "bob.jones@test.com", full_name="Bob Jones")

    res = client.get("/api/v1/admin/users?search=alice", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["email"] == "alice.smith@test.com"


def test_admin_list_users_filter_role(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    make_user(app_db, "js@test.com", role=UserRole.JOB_SEEKER)
    make_user(app_db, "rec@test.com", role=UserRole.RECRUITER)

    res = client.get("/api/v1/admin/users?role=RECRUITER", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["role"] == "RECRUITER"


def test_admin_list_users_filter_is_active(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    make_user(app_db, "active@test.com", is_active=True)
    make_user(app_db, "inactive@test.com", is_active=False)

    res = client.get("/api/v1/admin/users?is_active=false", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["email"] == "inactive@test.com"


def test_admin_get_user_details_jobseeker(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    js = make_user(app_db, "candidate@portal.com", role=UserRole.JOB_SEEKER)
    comp = make_company(app_db, "Test Corp")
    job = make_job(app_db, comp.id)
    make_application(app_db, js.id, job_id=job.id)

    res = client.get(f"/api/v1/admin/users/{js.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == js.id
    assert data["email"] == "candidate@portal.com"
    assert data["application_count"] == 1


def test_admin_get_user_details_recruiter(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Acme Inc")
    rec = make_user(app_db, "rec@acme.com", role=UserRole.RECRUITER, company_id=comp.id)
    make_job(app_db, comp.id, "Job 1")
    make_internship(app_db, comp.id, "Intern 1")

    res = client.get(f"/api/v1/admin/users/{rec.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["company"]["name"] == "Acme Inc"
    assert data["posted_jobs_count"] == 1
    assert data["posted_internships_count"] == 1


def test_admin_get_user_not_found(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    res = client.get("/api/v1/admin/users/9999", headers=auth_headers(admin))
    assert res.status_code == 404


def test_admin_deactivate_and_activate_user(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    target = make_user(app_db, "user.to.deactivate@test.com", is_active=True)

    # Deactivate
    res_deact = client.patch(
        f"/api/v1/admin/users/{target.id}/status",
        json={"is_active": False},
        headers=auth_headers(admin),
    )
    assert res_deact.status_code == 200
    assert res_deact.json()["is_active"] is False

    # Reactivate
    res_act = client.patch(
        f"/api/v1/admin/users/{target.id}/status",
        json={"is_active": True},
        headers=auth_headers(admin),
    )
    assert res_act.status_code == 200
    assert res_act.json()["is_active"] is True


def test_admin_cannot_deactivate_self(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    res = client.patch(
        f"/api/v1/admin/users/{admin.id}/status",
        json={"is_active": False},
        headers=auth_headers(admin),
    )
    assert res.status_code == 400
    assert "cannot deactivate their own account" in res.json()["detail"]


def test_deactivated_user_cannot_login(client: TestClient, app_db: Session):
    user = make_user(app_db, "deactivated@test.com", is_active=False)
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "deactivated@test.com", "password": "SecurePassword123!"},
    )
    assert res.status_code == 403
    assert "User account is deactivated" in res.json()["detail"]


# =============================================================================
# 4. Company Management Tests
# =============================================================================
def test_admin_list_companies(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp1 = make_company(app_db, "Google Cloud", industry="Cloud Computing")
    comp2 = make_company(app_db, "Tesla Motors", industry="Automotive")

    res = client.get("/api/v1/admin/companies?search=cloud", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["name"] == "Google Cloud"


def test_admin_get_company_details(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Meta Platforms")
    rec = make_user(app_db, "rec@meta.com", role=UserRole.RECRUITER, company_id=comp.id)
    make_job(app_db, comp.id, "Software Engineer")

    res = client.get(f"/api/v1/admin/companies/{comp.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "Meta Platforms"
    assert data["recruiter_count"] == 1
    assert data["job_count"] == 1
    assert len(data["recruiters"]) == 1
    assert data["recruiters"][0]["email"] == "rec@meta.com"


def test_admin_get_company_not_found(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    res = client.get("/api/v1/admin/companies/9999", headers=auth_headers(admin))
    assert res.status_code == 404


def test_admin_update_company_status(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "BioTech Corp")

    res = client.patch(
        f"/api/v1/admin/companies/{comp.id}/status",
        json={"is_active": False},
        headers=auth_headers(admin),
    )
    assert res.status_code == 200
    assert res.json()["is_active"] is False


# =============================================================================
# 5. Job Management & Moderation Tests
# =============================================================================
def test_admin_list_jobs_and_filters(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp1 = make_company(app_db, "Company Alpha")
    comp2 = make_company(app_db, "Company Beta")
    j1 = make_job(app_db, comp1.id, "React Developer", is_published=True, is_active=True)
    j2 = make_job(app_db, comp2.id, "Python Developer", is_published=False, is_active=True)

    # Filter by search
    res_search = client.get("/api/v1/admin/jobs?search=React", headers=auth_headers(admin))
    assert res_search.status_code == 200
    assert res_search.json()["total"] == 1

    # Filter by published
    res_pub = client.get("/api/v1/admin/jobs?is_published=false", headers=auth_headers(admin))
    assert res_pub.status_code == 200
    assert res_pub.json()["total"] == 1
    assert res_pub.json()["items"][0]["title"] == "Python Developer"


def test_admin_get_job_details(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Stripe")
    job = make_job(app_db, comp.id, "Payments Architect")

    res = client.get(f"/api/v1/admin/jobs/{job.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    assert res.json()["title"] == "Payments Architect"


def test_admin_moderate_job_publish_unpublish(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "GitHub")
    job = make_job(app_db, comp.id, "Staff Engineer", is_published=True)

    # Unpublish
    res_unpub = client.patch(f"/api/v1/admin/jobs/{job.id}/unpublish", headers=auth_headers(admin))
    assert res_unpub.status_code == 200
    assert res_unpub.json()["is_published"] is False

    # Publish
    res_pub = client.patch(f"/api/v1/admin/jobs/{job.id}/publish", headers=auth_headers(admin))
    assert res_pub.status_code == 200
    assert res_pub.json()["is_published"] is True


def test_admin_moderate_job_activate_deactivate(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Docker")
    job = make_job(app_db, comp.id, "Container Engineer", is_active=True)

    # Deactivate
    res_deact = client.patch(f"/api/v1/admin/jobs/{job.id}/deactivate", headers=auth_headers(admin))
    assert res_deact.status_code == 200
    assert res_deact.json()["is_active"] is False

    # Activate
    res_act = client.patch(f"/api/v1/admin/jobs/{job.id}/activate", headers=auth_headers(admin))
    assert res_act.status_code == 200
    assert res_act.json()["is_active"] is True


# =============================================================================
# 6. Internship Management & Moderation Tests
# =============================================================================
def test_admin_list_internships_and_filters(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Apple")
    i1 = make_internship(app_db, comp.id, "iOS Intern", is_published=True)
    i2 = make_internship(app_db, comp.id, "Hardware Intern", is_published=False)

    res = client.get("/api/v1/admin/internships?is_published=true", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "iOS Intern"


def test_admin_get_internship_details(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Netflix")
    intern = make_internship(app_db, comp.id, "Media Intern")

    res = client.get(f"/api/v1/admin/internships/{intern.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    assert res.json()["title"] == "Media Intern"


def test_admin_moderate_internship_publish_unpublish(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Spotify")
    intern = make_internship(app_db, comp.id, "Audio Intern", is_published=True)

    # Unpublish
    res_unpub = client.patch(f"/api/v1/admin/internships/{intern.id}/unpublish", headers=auth_headers(admin))
    assert res_unpub.status_code == 200
    assert res_unpub.json()["is_published"] is False

    # Publish
    res_pub = client.patch(f"/api/v1/admin/internships/{intern.id}/publish", headers=auth_headers(admin))
    assert res_pub.status_code == 200
    assert res_pub.json()["is_published"] is True


def test_admin_moderate_internship_activate_deactivate(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Airbnb")
    intern = make_internship(app_db, comp.id, "Growth Intern", is_active=True)

    # Deactivate
    res_deact = client.patch(f"/api/v1/admin/internships/{intern.id}/deactivate", headers=auth_headers(admin))
    assert res_deact.status_code == 200
    assert res_deact.json()["is_active"] is False

    # Activate
    res_act = client.patch(f"/api/v1/admin/internships/{intern.id}/activate", headers=auth_headers(admin))
    assert res_act.status_code == 200
    assert res_act.json()["is_active"] is True


# =============================================================================
# 7. Global Application Monitoring Tests
# =============================================================================
def test_admin_list_applications_global_oversight(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp1 = make_company(app_db, "Company One")
    comp2 = make_company(app_db, "Company Two")
    j1 = make_job(app_db, comp1.id, "Dev 1")
    i1 = make_internship(app_db, comp2.id, "Intern 1")
    cand1 = make_user(app_db, "cand1@test.com", full_name="Candidate One")
    cand2 = make_user(app_db, "cand2@test.com", full_name="Candidate Two")

    make_application(app_db, cand1.id, job_id=j1.id, status=ApplicationStatus.SUBMITTED)
    make_application(app_db, cand2.id, internship_id=i1.id, status=ApplicationStatus.ACCEPTED)

    # Global listing without filters
    res_all = client.get("/api/v1/admin/applications", headers=auth_headers(admin))
    assert res_all.status_code == 200
    assert res_all.json()["total"] == 2

    # Filter by status
    res_status = client.get("/api/v1/admin/applications?status=ACCEPTED", headers=auth_headers(admin))
    assert res_status.status_code == 200
    assert res_status.json()["total"] == 1
    assert res_status.json()["items"][0]["status"] == "ACCEPTED"

    # Filter by application type
    res_type = client.get("/api/v1/admin/applications?application_type=INTERNSHIP", headers=auth_headers(admin))
    assert res_type.status_code == 200
    assert res_type.json()["total"] == 1


def test_admin_get_application_details_with_audit_history(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    comp = make_company(app_db, "Apex Corp")
    job = make_job(app_db, comp.id, "Cloud Architect")
    cand = make_user(app_db, "applicant@apex.com", full_name="John Doe")
    app_record = make_application(app_db, cand.id, job_id=job.id, status=ApplicationStatus.UNDER_REVIEW)

    res = client.get(f"/api/v1/admin/applications/{app_record.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == app_record.id
    assert "status_history" in data
    assert len(data["status_history"]) >= 1
    assert data["status_history"][0]["new_status"] == "UNDER_REVIEW"


# =============================================================================
# 8. Security & Data Minimization Tests
# =============================================================================
def test_admin_security_no_sensitive_fields_exposed(client: TestClient, app_db: Session):
    admin = make_user(app_db, "admin@portal.com", role=UserRole.ADMIN)
    target = make_user(app_db, "confidential@portal.com")

    # List users response inspection
    res_list = client.get("/api/v1/admin/users", headers=auth_headers(admin))
    assert res_list.status_code == 200
    for u in res_list.json()["items"]:
        assert "password_hash" not in u
        assert "password" not in u
        assert "token" not in u

    # User details response inspection
    res_det = client.get(f"/api/v1/admin/users/{target.id}", headers=auth_headers(admin))
    assert res_det.status_code == 200
    details = res_det.json()
    assert "password_hash" not in details
    assert "password" not in details
    assert "secret" not in details
