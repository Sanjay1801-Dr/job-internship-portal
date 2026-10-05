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
from app.models.resume import Resume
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


def make_job(db: Session, company_id: int, title: str = "Backend Engineer") -> Job:
    job = Job(
        company_id=company_id,
        title=title,
        description="Engineering role",
        location="Remote",
        employment_type="FULL_TIME",
        is_active=True,
        is_published=True,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def make_internship(db: Session, company_id: int, title: str = "Backend Intern") -> Internship:
    internship = Internship(
        company_id=company_id,
        title=title,
        description="Internship role",
        location="Remote",
        duration="3 Months",
        internship_type="SUMMER",
        is_active=True,
        is_published=True,
    )
    db.add(internship)
    db.commit()
    db.refresh(internship)
    return internship


# ==============================================================================
# PHASE 11 PART 1 TESTS: APPLICATION TRACKING, STATUS HISTORY & APIS
# ==============================================================================

def test_initial_status_history_created_on_job_and_internship_applications(client: TestClient, app_db: Session):
    """Test 1: Initial status history record created automatically on application creation."""
    company = make_company(app_db, "AuditCorp")
    job = make_job(app_db, company.id, "Platform Engineer")
    internship = make_internship(app_db, company.id, "Platform Intern")
    candidate = make_user(app_db, "candidate1@test.com", UserRole.JOB_SEEKER, full_name="Candidate One")

    # 1. Apply to job
    resp_job = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={"cover_letter": "Passionate engineer."},
        headers=auth_headers(candidate),
    )
    assert resp_job.status_code == 201
    job_app_id = resp_job.json()["id"]

    # Verify initial history in database
    history_job = (
        app_db.query(ApplicationStatusHistory)
        .filter(ApplicationStatusHistory.application_id == job_app_id)
        .all()
    )
    assert len(history_job) == 1
    assert history_job[0].old_status is None
    assert history_job[0].new_status == "SUBMITTED"
    assert history_job[0].changed_by_id == candidate.id
    assert "submitted" in history_job[0].comment.lower()

    # 2. Apply to internship
    resp_intern = client.post(
        f"/api/v1/applications/internships/{internship.id}",
        json={"cover_letter": "Passionate intern."},
        headers=auth_headers(candidate),
    )
    assert resp_intern.status_code == 201
    intern_app_id = resp_intern.json()["id"]

    history_intern = (
        app_db.query(ApplicationStatusHistory)
        .filter(ApplicationStatusHistory.application_id == intern_app_id)
        .all()
    )
    assert len(history_intern) == 1
    assert history_intern[0].old_status is None
    assert history_intern[0].new_status == "SUBMITTED"
    assert history_intern[0].changed_by_id == candidate.id


def test_valid_status_transition_sequence_and_history_logging(client: TestClient, app_db: Session):
    """Test 2: Complete recruiter workflow: SUBMITTED -> UNDER_REVIEW -> SHORTLISTED -> INTERVIEW -> ACCEPTED."""
    company = make_company(app_db, "WorkflowCorp")
    recruiter = make_user(app_db, "recruiter@workflow.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "applicant@test.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={"cover_letter": "Hire me"},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    stages = [
        ("UNDER_REVIEW", "Reviewing resume and portfolio"),
        ("SHORTLISTED", "Top 5% candidate"),
        ("INTERVIEW", "Invited to system design round"),
        ("ACCEPTED", "Offer accepted"),
    ]

    for next_status, comment in stages:
        patch_resp = client.patch(
            f"/api/v1/applications/{app_id}/status",
            json={"status": next_status, "comment": comment},
            headers=auth_headers(recruiter),
        )
        assert patch_resp.status_code == 200
        data = patch_resp.json()
        assert data["status"] == next_status
        assert data["latest_status_change"]["new_status"] == next_status
        assert data["latest_status_change"]["comment"] == comment

    # Check total history records: initial + 4 transitions = 5
    hist_resp = client.get(
        f"/api/v1/applications/{app_id}/history",
        headers=auth_headers(recruiter),
    )
    assert hist_resp.status_code == 200
    items = hist_resp.json()
    assert len(items) == 5
    assert items[0]["new_status"] == "SUBMITTED"
    assert items[1]["old_status"] == "SUBMITTED"
    assert items[1]["new_status"] == "UNDER_REVIEW"
    assert items[2]["old_status"] == "UNDER_REVIEW"
    assert items[2]["new_status"] == "SHORTLISTED"
    assert items[3]["old_status"] == "SHORTLISTED"
    assert items[3]["new_status"] == "INTERVIEW"
    assert items[4]["old_status"] == "INTERVIEW"
    assert items[4]["new_status"] == "ACCEPTED"


def test_invalid_status_transition_rejected(client: TestClient, app_db: Session):
    """Test 3: Non-sequential or illegal status transitions are rejected with HTTP 400."""
    company = make_company(app_db, "RulesCorp")
    recruiter = make_user(app_db, "recruiter@rules.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "applicant@rules.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    # SUBMITTED directly to ACCEPTED is invalid -> 400
    invalid_resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "ACCEPTED"},
        headers=auth_headers(recruiter),
    )
    assert invalid_resp.status_code == 400
    assert "Invalid status transition" in invalid_resp.json()["detail"]


def test_recruiter_status_update_with_comment(client: TestClient, app_db: Session):
    """Test 4: Recruiter updates application status and includes an explanatory comment."""
    company = make_company(app_db, "CommentCorp")
    recruiter = make_user(app_db, "recruiter@comment.com", UserRole.RECRUITER, company_id=company.id, full_name="Alice Recruiter")
    candidate = make_user(app_db, "applicant@comment.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW", "comment": "Checking work experience."},
        headers=auth_headers(recruiter),
    )
    assert patch_resp.status_code == 200
    res_data = patch_resp.json()
    assert res_data["latest_status_change"]["comment"] == "Checking work experience."
    assert res_data["latest_status_change"]["changed_by_name"] == "Alice Recruiter"


def test_unauthorized_recruiter_status_update_rejected(client: TestClient, app_db: Session):
    """Test 5: Foreign recruiter and unaffiliated recruiter cannot update application status."""
    company_a = make_company(app_db, "CompanyA")
    company_b = make_company(app_db, "CompanyB")
    recruiter_b = make_user(app_db, "recruiter_b@companyb.com", UserRole.RECRUITER, company_id=company_b.id)
    recruiter_unaffiliated = make_user(app_db, "orphan@recruiter.com", UserRole.RECRUITER, company_id=None)
    candidate = make_user(app_db, "candidate@test.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company_a.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    # Foreign recruiter -> 403
    resp_foreign = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter_b),
    )
    assert resp_foreign.status_code == 403

    # Unaffiliated recruiter -> 403
    resp_unaff = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter_unaffiliated),
    )
    assert resp_unaff.status_code == 403


def test_candidate_withdrawal_with_reason_and_history(client: TestClient, app_db: Session):
    """Test 6: Candidate withdraws application with optional reason; history is appended."""
    company = make_company(app_db, "WithdrawCorp")
    candidate = make_user(app_db, "withdrawer@test.com", UserRole.JOB_SEEKER, full_name="Bob Candidate")
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    # Withdraw with reason
    with_resp = client.post(
        f"/api/v1/applications/{app_id}/withdraw",
        json={"reason": "Relocating to another city."},
        headers=auth_headers(candidate),
    )
    assert with_resp.status_code == 200
    assert with_resp.json()["status"] == "WITHDRAWN"
    assert with_resp.json()["withdrawn_at"] is not None

    # Verify history audit
    hist_resp = client.get(
        f"/api/v1/applications/{app_id}/history",
        headers=auth_headers(candidate),
    )
    assert hist_resp.status_code == 200
    items = hist_resp.json()
    assert len(items) == 2
    assert items[1]["old_status"] == "SUBMITTED"
    assert items[1]["new_status"] == "WITHDRAWN"
    assert items[1]["comment"] == "Relocating to another city."
    assert items[1]["changed_by_name"] == "Bob Candidate"


def test_unauthorized_candidate_withdrawal_rejected(client: TestClient, app_db: Session):
    """Test 7: Other candidates or recruiters cannot withdraw an application."""
    company = make_company(app_db, "ProtectCorp")
    recruiter = make_user(app_db, "recruiter@protect.com", UserRole.RECRUITER, company_id=company.id)
    candidate_a = make_user(app_db, "candidate_a@test.com", UserRole.JOB_SEEKER)
    candidate_b = make_user(app_db, "candidate_b@test.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate_a),
    )
    app_id = app_resp.json()["id"]

    # Candidate B attempts to withdraw Candidate A's application -> 403
    resp_b = client.post(
        f"/api/v1/applications/{app_id}/withdraw",
        json={"reason": "Malicious attempt"},
        headers=auth_headers(candidate_b),
    )
    assert resp_b.status_code == 403

    # Recruiter attempts candidate withdrawal endpoint -> 403
    resp_rec = client.post(
        f"/api/v1/applications/{app_id}/withdraw",
        json={},
        headers=auth_headers(recruiter),
    )
    assert resp_rec.status_code == 403


def test_history_retrieval_safe_fields_and_no_leakage(client: TestClient, app_db: Session):
    """Test 8: History endpoint returns only safe, sanitized fields and no credentials or internals."""
    company = make_company(app_db, "SanitizeCorp")
    recruiter = make_user(app_db, "recruiter@sanitize.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "candidate@sanitize.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW", "comment": "Safe review note"},
        headers=auth_headers(recruiter),
    )

    hist_resp = client.get(
        f"/api/v1/applications/{app_id}/history",
        headers=auth_headers(candidate),
    )
    assert hist_resp.status_code == 200
    items = hist_resp.json()
    assert len(items) == 2

    for item in items:
        # Expected safe keys
        assert "id" in item
        assert "application_id" in item
        assert "old_status" in item
        assert "new_status" in item
        assert "changed_by" in item
        assert "changed_at" in item
        assert "comment" in item
        # Forbidden sensitive keys
        assert "password" not in item
        assert "password_hash" not in item
        assert "token" not in item
        assert "storage_path" not in item


def test_candidate_history_ownership(client: TestClient, app_db: Session):
    """Test 9: Candidate can only access status history for their own applications."""
    company = make_company(app_db, "OwnershipCorp")
    candidate_a = make_user(app_db, "user_a@test.com", UserRole.JOB_SEEKER)
    candidate_b = make_user(app_db, "user_b@test.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={},
        headers=auth_headers(candidate_a),
    )
    app_id = app_resp.json()["id"]

    # Candidate A gets 200
    res_a = client.get(f"/api/v1/applications/{app_id}/history", headers=auth_headers(candidate_a))
    assert res_a.status_code == 200

    # Candidate B gets 403
    res_b = client.get(f"/api/v1/applications/{app_id}/history", headers=auth_headers(candidate_b))
    assert res_b.status_code == 403


def test_recruiter_company_isolation_on_history(client: TestClient, app_db: Session):
    """Test 10: Recruiter can only view status history for applications belonging to their company."""
    company_1 = make_company(app_db, "CompanyOne")
    company_2 = make_company(app_db, "CompanyTwo")
    recruiter_1 = make_user(app_db, "rec1@company1.com", UserRole.RECRUITER, company_id=company_1.id)
    recruiter_2 = make_user(app_db, "rec2@company2.com", UserRole.RECRUITER, company_id=company_2.id)
    candidate = make_user(app_db, "shared_applicant@test.com", UserRole.JOB_SEEKER)
    job_1 = make_job(app_db, company_1.id)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job_1.id}",
        json={},
        headers=auth_headers(candidate),
    )
    app_id = app_resp.json()["id"]

    # Recruiter 1 (same company) -> 200
    res_rec1 = client.get(f"/api/v1/applications/{app_id}/history", headers=auth_headers(recruiter_1))
    assert res_rec1.status_code == 200

    # Recruiter 2 (different company) -> 403
    res_rec2 = client.get(f"/api/v1/applications/{app_id}/history", headers=auth_headers(recruiter_2))
    assert res_rec2.status_code == 403


def test_candidate_application_status_filtering(client: TestClient, app_db: Session):
    """Test 11: Candidate can filter personal applications by status."""
    company = make_company(app_db, "FilterCorp")
    recruiter = make_user(app_db, "rec@filter.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "filter_cand@test.com", UserRole.JOB_SEEKER)
    job1 = make_job(app_db, company.id, "Job 1")
    job2 = make_job(app_db, company.id, "Job 2")

    # Apply to job 1 and advance to UNDER_REVIEW
    resp1 = client.post(f"/api/v1/applications/jobs/{job1.id}", json={}, headers=auth_headers(candidate))
    app1_id = resp1.json()["id"]
    client.patch(
        f"/api/v1/applications/{app1_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter),
    )

    # Apply to job 2 and leave as SUBMITTED
    client.post(f"/api/v1/applications/jobs/{job2.id}", json={}, headers=auth_headers(candidate))

    # Query filtered by UNDER_REVIEW
    res_review = client.get(
        "/api/v1/applications/me?status=UNDER_REVIEW",
        headers=auth_headers(candidate),
    )
    assert res_review.status_code == 200
    data = res_review.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "UNDER_REVIEW"

    # Query filtered by SUBMITTED
    res_sub = client.get(
        "/api/v1/applications/me?status=SUBMITTED",
        headers=auth_headers(candidate),
    )
    assert res_sub.status_code == 200
    assert res_sub.json()["total"] == 1
    assert res_sub.json()["items"][0]["status"] == "SUBMITTED"


def test_candidate_application_pagination(client: TestClient, app_db: Session):
    """Test 12: Candidate application list pagination metadata conforms to standards."""
    company = make_company(app_db, "PageCorp")
    candidate = make_user(app_db, "page_cand@test.com", UserRole.JOB_SEEKER)

    # Create 3 jobs and apply to all
    for i in range(3):
        job = make_job(app_db, company.id, f"Role {i}")
        client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))

    # Page 1, page_size=2
    res_p1 = client.get("/api/v1/applications/me?page=1&page_size=2", headers=auth_headers(candidate))
    assert res_p1.status_code == 200
    p1_data = res_p1.json()
    assert len(p1_data["items"]) == 2
    assert p1_data["total"] == 3
    assert p1_data["page"] == 1
    assert p1_data["page_size"] == 2
    assert p1_data["total_pages"] == 2

    # Page 2, page_size=2
    res_p2 = client.get("/api/v1/applications/me?page=2&page_size=2", headers=auth_headers(candidate))
    assert res_p2.status_code == 200
    p2_data = res_p2.json()
    assert len(p2_data["items"]) == 1
    assert p2_data["page"] == 2


def test_recruiter_filtering_by_job_internship_and_aliases(client: TestClient, app_db: Session):
    """Test 13: Recruiter can filter company applications by job, internship, and query aliases."""
    company = make_company(app_db, "RecFilterCorp")
    recruiter = make_user(app_db, "rec@recfilter.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@recfilter.com", UserRole.JOB_SEEKER)

    job = make_job(app_db, company.id, "Target Job")
    internship = make_internship(app_db, company.id, "Target Internship")

    client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    client.post(f"/api/v1/applications/internships/{internship.id}", json={}, headers=auth_headers(candidate))

    # Filter by job_id
    res_job = client.get(f"/api/v1/applications/company?job_id={job.id}", headers=auth_headers(recruiter))
    assert res_job.status_code == 200
    assert res_job.json()["total"] == 1

    # Filter using alias 'job'
    res_job_alias = client.get(f"/api/v1/applications/company?job={job.id}", headers=auth_headers(recruiter))
    assert res_job_alias.status_code == 200
    assert res_job_alias.json()["total"] == 1

    # Filter by internship_id
    res_intern = client.get(f"/api/v1/applications/company?internship_id={internship.id}", headers=auth_headers(recruiter))
    assert res_intern.status_code == 200
    assert res_intern.json()["total"] == 1

    # Filter using alias 'internship'
    res_intern_alias = client.get(f"/api/v1/applications/company?internship={internship.id}", headers=auth_headers(recruiter))
    assert res_intern_alias.status_code == 200
    assert res_intern_alias.json()["total"] == 1


def test_history_chronological_ordering(client: TestClient, app_db: Session):
    """Test 14: History records are returned in strict ascending chronological order."""
    company = make_company(app_db, "ChronoCorp")
    recruiter = make_user(app_db, "rec@chrono.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@chrono.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter),
    )
    client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "SHORTLISTED"},
        headers=auth_headers(recruiter),
    )
    client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "INTERVIEW"},
        headers=auth_headers(recruiter),
    )

    hist_resp = client.get(f"/api/v1/applications/{app_id}/history", headers=auth_headers(candidate))
    items = hist_resp.json()
    assert len(items) == 4

    timestamps = [item["changed_at"] for item in items]
    assert timestamps == sorted(timestamps)
    assert items[0]["new_status"] == "SUBMITTED"
    assert items[1]["new_status"] == "UNDER_REVIEW"
    assert items[2]["new_status"] == "SHORTLISTED"
    assert items[3]["new_status"] == "INTERVIEW"


def test_status_change_comment_length_validation(client: TestClient, app_db: Session):
    """Test 15: Status change comment has reasonable length limits (max 1,000 characters)."""
    company = make_company(app_db, "LimitCorp")
    recruiter = make_user(app_db, "rec@limit.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@limit.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    # 1,001 characters should fail validation -> 422
    huge_comment = "a" * 1001
    fail_resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW", "comment": huge_comment},
        headers=auth_headers(recruiter),
    )
    assert fail_resp.status_code == 422

    # Exactly 1,000 characters should succeed -> 200
    valid_comment = "a" * 1000
    ok_resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW", "comment": valid_comment},
        headers=auth_headers(recruiter),
    )
    assert ok_resp.status_code == 200


def test_accepted_terminal_status_transitions(client: TestClient, app_db: Session):
    """Test 16: ACCEPTED status is terminal; cannot transition further or be withdrawn."""
    company = make_company(app_db, "AcceptedCorp")
    recruiter = make_user(app_db, "rec@accepted.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@accepted.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    client.patch(f"/api/v1/applications/{app_id}/status", json={"status": "UNDER_REVIEW"}, headers=auth_headers(recruiter))
    client.patch(f"/api/v1/applications/{app_id}/status", json={"status": "SHORTLISTED"}, headers=auth_headers(recruiter))
    client.patch(f"/api/v1/applications/{app_id}/status", json={"status": "ACCEPTED"}, headers=auth_headers(recruiter))

    # Attempt to transition from ACCEPTED to UNDER_REVIEW -> 400
    bad_transition = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter),
    )
    assert bad_transition.status_code == 400

    # Attempt to withdraw an ACCEPTED application -> 400
    bad_withdraw = client.post(
        f"/api/v1/applications/{app_id}/withdraw",
        json={},
        headers=auth_headers(candidate),
    )
    assert bad_withdraw.status_code == 400


def test_rejected_application_transition_and_reopening(client: TestClient, app_db: Session):
    """Test 17: Application rejection and allowed re-opening workflow (REJECTED -> UNDER_REVIEW)."""
    company = make_company(app_db, "RejectCorp")
    recruiter = make_user(app_db, "rec@reject.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@reject.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    # Reject from SUBMITTED
    rej_resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "REJECTED", "comment": "Position temporarily closed."},
        headers=auth_headers(recruiter),
    )
    assert rej_resp.status_code == 200
    assert rej_resp.json()["status"] == "REJECTED"

    # Attempt illegal transition: REJECTED -> SHORTLISTED -> 400
    illegal = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "SHORTLISTED"},
        headers=auth_headers(recruiter),
    )
    assert illegal.status_code == 400

    # Allowed reopening: REJECTED -> UNDER_REVIEW -> 200
    reopen = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW", "comment": "Reopening candidate consideration."},
        headers=auth_headers(recruiter),
    )
    assert reopen.status_code == 200
    assert reopen.json()["status"] == "UNDER_REVIEW"


def test_withdrawn_application_is_terminal(client: TestClient, app_db: Session):
    """Test 18: WITHDRAWN application cannot be modified by recruiter or re-withdrawn."""
    company = make_company(app_db, "TerminalCorp")
    recruiter = make_user(app_db, "rec@terminal.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@terminal.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    client.post(f"/api/v1/applications/{app_id}/withdraw", json={}, headers=auth_headers(candidate))

    # Recruiter attempts status update on withdrawn application -> 400
    rec_update = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW"},
        headers=auth_headers(recruiter),
    )
    assert rec_update.status_code == 400
    assert "Cannot change status of a withdrawn application" in rec_update.json()["detail"]

    # Candidate attempts duplicate withdraw -> 400
    dup_with = client.post(
        f"/api/v1/applications/{app_id}/withdraw",
        json={},
        headers=auth_headers(candidate),
    )
    assert dup_with.status_code == 400
    assert "already been withdrawn" in dup_with.json()["detail"]


def test_recruiter_cannot_manually_set_withdrawn_status(client: TestClient, app_db: Session):
    """Test 19: Recruiters cannot manually force WITHDRAWN status via PATCH /status."""
    company = make_company(app_db, "NoRecWithdrawCorp")
    recruiter = make_user(app_db, "rec@norec.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@norec.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "WITHDRAWN"},
        headers=auth_headers(recruiter),
    )
    assert resp.status_code == 400
    assert "Only the candidate can withdraw" in resp.json()["detail"]


def test_status_update_same_status_rejected(client: TestClient, app_db: Session):
    """Test 20: Updating application to its existing current status is rejected with HTTP 400."""
    company = make_company(app_db, "SameStatusCorp")
    recruiter = make_user(app_db, "rec@samestatus.com", UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(app_db, "cand@samestatus.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    same_resp = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "SUBMITTED"},
        headers=auth_headers(recruiter),
    )
    assert same_resp.status_code == 400
    assert "already in SUBMITTED status" in same_resp.json()["detail"]


def test_admin_global_access_to_status_and_history(client: TestClient, app_db: Session):
    """Test 21: Administrators have global review access to application details and status history."""
    company = make_company(app_db, "AdminCorp")
    admin = make_user(app_db, "admin@platform.com", UserRole.ADMIN)
    candidate = make_user(app_db, "cand@admin.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    app_resp = client.post(f"/api/v1/applications/jobs/{job.id}", json={}, headers=auth_headers(candidate))
    app_id = app_resp.json()["id"]

    # Admin updates status
    patch_admin = client.patch(
        f"/api/v1/applications/{app_id}/status",
        json={"status": "UNDER_REVIEW", "comment": "Admin audit override."},
        headers=auth_headers(admin),
    )
    assert patch_admin.status_code == 200

    # Admin reads history
    hist_admin = client.get(f"/api/v1/applications/{app_id}/history", headers=auth_headers(admin))
    assert hist_admin.status_code == 200
    assert len(hist_admin.json()) == 2


def test_regression_phase_10_resume_preservation_and_tracking(client: TestClient, app_db: Session):
    """Test 22: Resume attached to application is reflected in tracking responses and history remains valid."""
    company = make_company(app_db, "ResumeTrackCorp")
    candidate = make_user(app_db, "resume_cand@test.com", UserRole.JOB_SEEKER)
    job = make_job(app_db, company.id)

    resume = Resume(
        user_id=candidate.id,
        original_filename="Software_Engineer_Resume.pdf",
        stored_filename="test_uuid.pdf",
        storage_path="storage/resumes/test_uuid.pdf",
        file_size=2048,
        mime_type="application/pdf",
        file_extension=".pdf",
        is_default=True,
    )
    app_db.add(resume)
    app_db.commit()
    app_db.refresh(resume)

    app_resp = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        json={"resume_id": resume.id},
        headers=auth_headers(candidate),
    )
    assert app_resp.status_code == 201
    data = app_resp.json()
    assert data["resume_id"] == resume.id
    assert data["resume_filename"] == "Software_Engineer_Resume.pdf"
    assert data["latest_status_change"]["new_status"] == "SUBMITTED"

    # Detail view with history
    detail_resp = client.get(f"/api/v1/applications/{data['id']}", headers=auth_headers(candidate))
    assert detail_resp.status_code == 200
    det_data = detail_resp.json()
    assert det_data["resume_filename"] == "Software_Engineer_Resume.pdf"
    assert len(det_data["status_history"]) == 1
