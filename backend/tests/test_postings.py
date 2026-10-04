import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.user import User, UserRole


@pytest.fixture(scope="function")
def posting_db():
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
def client(posting_db: Session):
    def override_get_db():
        try:
            yield posting_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


def make_user(
    db: Session,
    email: str,
    role: UserRole = UserRole.RECRUITER,
    company_id: int = None,
) -> User:
    user = User(
        full_name=f"User {role.value}",
        email=email,
        password_hash=hash_password("PostingPass123!"),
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
    company = Company(name=name, location="New York, NY", is_active=True)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


# ==============================================================================
# Job Posting Tests
# ==============================================================================

def test_public_and_draft_job_visibility(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "Nexus Cloud")
    recruiter = make_user(posting_db, "nexus_rec@nexus.com", role=UserRole.RECRUITER, company_id=company.id)
    headers = auth_headers(recruiter)

    # 1. Create a published job
    pub_res = client.post(
        "/api/v1/jobs",
        json={
            "title": "Principal Python Engineer",
            "description": "Architect enterprise high-availability distributed systems.",
            "location": "Remote",
            "is_published": True,
            "is_active": True,
            "salary_min": 140000,
            "salary_max": 180000,
        },
        headers=headers,
    )
    assert pub_res.status_code == 201
    pub_job_id = pub_res.json()["id"]

    # 2. Create a draft job
    draft_res = client.post(
        "/api/v1/jobs",
        json={
            "title": "Confidential Staff Architect",
            "description": "Stealth core engineering team architecture role.",
            "location": "New York, NY",
            "is_published": False,
            "is_active": True,
        },
        headers=headers,
    )
    assert draft_res.status_code == 201
    draft_job_id = draft_res.json()["id"]

    # 3. Create an inactive job
    inactive_res = client.post(
        "/api/v1/jobs",
        json={
            "title": "Closed DevOps Engineer",
            "description": "Legacy pipeline migration role (closed).",
            "location": "Boston, MA",
            "is_published": True,
            "is_active": False,
        },
        headers=headers,
    )
    assert inactive_res.status_code == 201
    inactive_job_id = inactive_res.json()["id"]

    # Public list: only published and active jobs returned
    public_list = client.get("/api/v1/jobs")
    assert public_list.status_code == 200
    job_ids = [j["id"] for j in public_list.json()["items"]]
    assert pub_job_id in job_ids
    assert draft_job_id not in job_ids
    assert inactive_job_id not in job_ids

    # Public get: published works
    get_pub = client.get(f"/api/v1/jobs/{pub_job_id}")
    assert get_pub.status_code == 200
    assert get_pub.json()["id"] == pub_job_id
    assert get_pub.json()["company"]["name"] == "Nexus Cloud"

    # Public get: draft returns 404
    get_draft = client.get(f"/api/v1/jobs/{draft_job_id}")
    assert get_draft.status_code == 404

    # Public get: inactive returns 404
    get_inactive = client.get(f"/api/v1/jobs/{inactive_job_id}")
    assert get_inactive.status_code == 404

    # Recruiter of Nexus Cloud can view draft and inactive via ID
    rec_get_draft = client.get(f"/api/v1/jobs/{draft_job_id}", headers=headers)
    assert rec_get_draft.status_code == 200
    assert rec_get_draft.json()["is_published"] is False

    # Recruiter my-company endpoint returns all 3 postings
    my_company_res = client.get("/api/v1/jobs/my-company", headers=headers)
    assert my_company_res.status_code == 200
    my_job_ids = [j["id"] for j in my_company_res.json()["items"]]
    assert len(my_job_ids) == 3


def test_recruiter_job_creation_and_ownership(client: TestClient, posting_db: Session):
    company_a = make_company(posting_db, "Apex Corp")
    company_b = make_company(posting_db, "Beta Corp")

    recruiter_a = make_user(posting_db, "rec_a@apex.com", role=UserRole.RECRUITER, company_id=company_a.id)
    recruiter_b = make_user(posting_db, "rec_b@beta.com", role=UserRole.RECRUITER, company_id=company_b.id)
    recruiter_no_co = make_user(posting_db, "rec_none@hiring.com", role=UserRole.RECRUITER, company_id=None)

    # 1. Recruiter without company cannot post jobs
    res_no_co = client.post(
        "/api/v1/jobs",
        json={"title": "Test Engineer", "description": "Writing tests for portal applications.", "location": "Remote"},
        headers=auth_headers(recruiter_no_co),
    )
    assert res_no_co.status_code == 403

    # 2. Recruiter A creates job for company A (company_id automatically derived)
    res_a = client.post(
        "/api/v1/jobs",
        json={"title": "Backend Developer", "description": "FastAPI microservices development.", "location": "Austin, TX"},
        headers=auth_headers(recruiter_a),
    )
    assert res_a.status_code == 201
    job_a = res_a.json()
    assert job_a["company_id"] == company_a.id

    # 3. Recruiter A cannot claim company B
    res_spoof = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_b.id,
            "title": "Spoofed Job",
            "description": "Attempting to post for another company.",
            "location": "Austin, TX",
        },
        headers=auth_headers(recruiter_a),
    )
    assert res_spoof.status_code == 403

    # 4. Recruiter B cannot update or delete Recruiter A's job
    res_b_update = client.put(
        f"/api/v1/jobs/{job_a['id']}",
        json={"title": "Hacked Title"},
        headers=auth_headers(recruiter_b),
    )
    assert res_b_update.status_code == 403

    res_b_del = client.delete(f"/api/v1/jobs/{job_a['id']}", headers=auth_headers(recruiter_b))
    assert res_b_del.status_code == 403


def test_job_lifecycle_endpoints(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "Lifecycle Systems")
    recruiter = make_user(posting_db, "lead@lifecycle.com", role=UserRole.RECRUITER, company_id=company.id)
    headers = auth_headers(recruiter)

    # Create job in draft status
    res = client.post(
        "/api/v1/jobs",
        json={
            "title": "Machine Learning Engineer",
            "description": "Fine-tuning PyTorch transformer models.",
            "location": "San Francisco, CA",
            "is_published": False,
            "is_active": True,
        },
        headers=headers,
    )
    job_id = res.json()["id"]
    assert res.json()["is_published"] is False

    # 1. Publish
    pub_res = client.post(f"/api/v1/jobs/{job_id}/publish", headers=headers)
    assert pub_res.status_code == 200
    assert pub_res.json()["is_published"] is True

    # 2. Unpublish
    unpub_res = client.post(f"/api/v1/jobs/{job_id}/unpublish", headers=headers)
    assert unpub_res.status_code == 200
    assert unpub_res.json()["is_published"] is False

    # 3. Deactivate
    deact_res = client.post(f"/api/v1/jobs/{job_id}/deactivate", headers=headers)
    assert deact_res.status_code == 200
    assert deact_res.json()["is_active"] is False

    # 4. Activate
    act_res = client.post(f"/api/v1/jobs/{job_id}/activate", headers=headers)
    assert act_res.status_code == 200
    assert act_res.json()["is_active"] is True

    # 5. Delete
    del_res = client.delete(f"/api/v1/jobs/{job_id}", headers=headers)
    assert del_res.status_code == 204

    # Verify 404
    assert client.get(f"/api/v1/jobs/{job_id}", headers=headers).status_code == 404


def test_job_validation_rules(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "ValidaCorp")
    recruiter = make_user(posting_db, "validator@valida.com", role=UserRole.RECRUITER, company_id=company.id)
    headers = auth_headers(recruiter)

    # Short title (< 3 chars)
    res_short = client.post(
        "/api/v1/jobs",
        json={"title": "Go", "description": "Valid description length here.", "location": "Remote"},
        headers=headers,
    )
    assert res_short.status_code == 422

    # Negative salary
    res_neg_sal = client.post(
        "/api/v1/jobs",
        json={
            "title": "Golang Engineer",
            "description": "Valid description length here.",
            "location": "Remote",
            "salary_min": -50000,
        },
        headers=headers,
    )
    assert res_neg_sal.status_code == 422

    # salary_max < salary_min
    res_bad_range = client.post(
        "/api/v1/jobs",
        json={
            "title": "Golang Engineer",
            "description": "Valid description length here.",
            "location": "Remote",
            "salary_min": 100000,
            "salary_max": 80000,
        },
        headers=headers,
    )
    assert res_bad_range.status_code == 422


# ==============================================================================
# Internship Posting Tests
# ==============================================================================

def test_public_and_draft_internship_visibility(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "InnovateLab")
    recruiter = make_user(posting_db, "rec@innovate.com", role=UserRole.RECRUITER, company_id=company.id)
    headers = auth_headers(recruiter)

    # Published internship
    pub_res = client.post(
        "/api/v1/internships",
        json={
            "title": "Frontend Engineering Intern",
            "description": "React and Tailwind web interface internship.",
            "location": "Remote",
            "duration": "12 Weeks",
            "stipend": "$40/hr",
            "is_published": True,
            "is_active": True,
        },
        headers=headers,
    )
    assert pub_res.status_code == 201
    pub_id = pub_res.json()["id"]

    # Draft internship
    draft_res = client.post(
        "/api/v1/internships",
        json={
            "title": "Fall Co-op Intern",
            "description": "Autumn engineering semester co-op program.",
            "location": "San Jose, CA",
            "duration": "16 Weeks",
            "is_published": False,
            "is_active": True,
        },
        headers=headers,
    )
    assert draft_res.status_code == 201
    draft_id = draft_res.json()["id"]

    # Public list shows published only
    pub_list = client.get("/api/v1/internships")
    assert pub_list.status_code == 200
    intern_ids = [i["id"] for i in pub_list.json()["items"]]
    assert pub_id in intern_ids
    assert draft_id not in intern_ids

    # Public detail: published works
    get_pub = client.get(f"/api/v1/internships/{pub_id}")
    assert get_pub.status_code == 200
    assert get_pub.json()["company"]["name"] == "InnovateLab"

    # Public detail: draft returns 404
    get_draft = client.get(f"/api/v1/internships/{draft_id}")
    assert get_draft.status_code == 404


def test_internship_lifecycle_and_ownership(client: TestClient, posting_db: Session):
    company_a = make_company(posting_db, "Alpha Robotics")
    company_b = make_company(posting_db, "Beta Robotics")

    rec_a = make_user(posting_db, "rec_a@alpha.com", role=UserRole.RECRUITER, company_id=company_a.id)
    rec_b = make_user(posting_db, "rec_b@beta.com", role=UserRole.RECRUITER, company_id=company_b.id)

    # Recruiter A creates internship
    res_create = client.post(
        "/api/v1/internships",
        json={
            "title": "Robotics Software Intern",
            "description": "ROS2 and computer vision navigation algorithms.",
            "location": "Pittsburgh, PA",
            "duration": "3 Months",
            "stipend": "$35/hr",
        },
        headers=auth_headers(rec_a),
    )
    assert res_create.status_code == 201
    intern_id = res_create.json()["id"]

    # Recruiter B cannot update A's internship
    res_b_update = client.put(
        f"/api/v1/internships/{intern_id}",
        json={"title": "Hacked Internship"},
        headers=auth_headers(rec_b),
    )
    assert res_b_update.status_code == 403

    # Recruiter A publishes and unpublishes
    res_pub = client.post(f"/api/v1/internships/{intern_id}/publish", headers=auth_headers(rec_a))
    assert res_pub.status_code == 200
    assert res_pub.json()["is_published"] is True

    res_unpub = client.post(f"/api/v1/internships/{intern_id}/unpublish", headers=auth_headers(rec_a))
    assert res_unpub.status_code == 200
    assert res_unpub.json()["is_published"] is False

    # Recruiter A deactivates and activates
    res_deact = client.post(f"/api/v1/internships/{intern_id}/deactivate", headers=auth_headers(rec_a))
    assert res_deact.status_code == 200
    assert res_deact.json()["is_active"] is False

    res_act = client.post(f"/api/v1/internships/{intern_id}/activate", headers=auth_headers(rec_a))
    assert res_act.status_code == 200
    assert res_act.json()["is_active"] is True

    # Recruiter A deletes
    res_del = client.delete(f"/api/v1/internships/{intern_id}", headers=auth_headers(rec_a))
    assert res_del.status_code == 204


def test_jobseeker_cannot_mutate_postings(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "Secure Firm")
    seeker = make_user(posting_db, "seeker_mutate@portal.com", role=UserRole.JOB_SEEKER)
    headers = auth_headers(seeker)

    # Jobseeker cannot post job
    res_job = client.post(
        "/api/v1/jobs",
        json={"title": "Hacked Job", "description": "Attempting jobseeker posting.", "location": "Remote"},
        headers=headers,
    )
    assert res_job.status_code == 403

    # Jobseeker cannot post internship
    res_intern = client.post(
        "/api/v1/internships",
        json={"title": "Hacked Intern", "description": "Attempting internship posting.", "location": "Remote", "duration": "10 Wks"},
        headers=headers,
    )
    assert res_intern.status_code == 403


def test_admin_global_management(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "Enterprise Partners")
    admin = make_user(posting_db, "admin_postings@portal.com", role=UserRole.ADMIN)
    headers = auth_headers(admin)

    # Admin creates job for company
    res_job = client.post(
        "/api/v1/jobs",
        json={
            "company_id": company.id,
            "title": "Admin Created Job",
            "description": "Platform administrator created job listing.",
            "location": "Chicago, IL",
        },
        headers=headers,
    )
    assert res_job.status_code == 201
    job_id = res_job.json()["id"]

    # Admin updates job
    res_up = client.put(f"/api/v1/jobs/{job_id}", json={"location": "Global Remote"}, headers=headers)
    assert res_up.status_code == 200
    assert res_up.json()["location"] == "Global Remote"

    # Admin deletes job
    res_del = client.delete(f"/api/v1/jobs/{job_id}", headers=headers)
    assert res_del.status_code == 204


def test_posting_edge_cases_and_permissions(client: TestClient, posting_db: Session):
    company = make_company(posting_db, "Edge Cases Inc")
    recruiter = make_user(posting_db, "rec_edge@edge.com", role=UserRole.RECRUITER, company_id=company.id)
    recruiter_no_co = make_user(posting_db, "rec_noco_edge@edge.com", role=UserRole.RECRUITER, company_id=None)
    seeker = make_user(posting_db, "seeker_edge@edge.com", role=UserRole.JOB_SEEKER)

    # 1. Recruiter without company cannot post internship
    res_no_co_intern = client.post(
        "/api/v1/internships",
        json={"title": "Test Intern", "description": "Internship testing.", "location": "Remote", "duration": "3 Months"},
        headers=auth_headers(recruiter_no_co),
    )
    assert res_no_co_intern.status_code == 403

    # 2. Recruiter creates job, then performs PATCH
    res_job = client.post(
        "/api/v1/jobs",
        json={"title": "Cloud Architect", "description": "Cloud migration infrastructure.", "location": "Dallas, TX"},
        headers=auth_headers(recruiter),
    )
    assert res_job.status_code == 201
    job_id = res_job.json()["id"]

    patch_res = client.patch(
        f"/api/v1/jobs/{job_id}",
        json={"location": "Austin, TX"},
        headers=auth_headers(recruiter),
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["location"] == "Austin, TX"

    # 3. Recruiter creates internship, then performs PATCH
    res_intern = client.post(
        "/api/v1/internships",
        json={"title": "AI Intern", "description": "Transformer model exploration.", "location": "Dallas, TX", "duration": "3 Months"},
        headers=auth_headers(recruiter),
    )
    assert res_intern.status_code == 201
    intern_id = res_intern.json()["id"]

    patch_intern_res = client.patch(
        f"/api/v1/internships/{intern_id}",
        json={"duration": "6 Months"},
        headers=auth_headers(recruiter),
    )
    assert patch_intern_res.status_code == 200
    assert patch_intern_res.json()["duration"] == "6 Months"

    # 4. Jobseeker cannot mutate job or internship (PUT, DELETE, publish)
    assert client.put(f"/api/v1/jobs/{job_id}", json={"title": "Hacked"}, headers=auth_headers(seeker)).status_code == 403
    assert client.delete(f"/api/v1/jobs/{job_id}", headers=auth_headers(seeker)).status_code == 403
    assert client.post(f"/api/v1/jobs/{job_id}/publish", headers=auth_headers(seeker)).status_code == 403

    assert client.put(f"/api/v1/internships/{intern_id}", json={"title": "Hacked"}, headers=auth_headers(seeker)).status_code == 403
    assert client.delete(f"/api/v1/internships/{intern_id}", headers=auth_headers(seeker)).status_code == 403
    assert client.post(f"/api/v1/internships/{intern_id}/publish", headers=auth_headers(seeker)).status_code == 403

    # 5. Negative stipend validation
    res_neg_stipend = client.post(
        "/api/v1/internships",
        json={"title": "Negative Stipend", "description": "Invalid stipend value.", "location": "Remote", "duration": "3 Months", "stipend": "-500"},
        headers=auth_headers(recruiter),
    )
    assert res_neg_stipend.status_code == 422


