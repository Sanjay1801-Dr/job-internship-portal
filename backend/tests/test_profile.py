from datetime import date
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.profile import ExperienceType, ProficiencyLevel
from app.models.user import User, UserRole


@pytest.fixture(scope="function")
def profile_test_db():
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(test_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(profile_test_db: Session):
    def override_get_db():
        try:
            yield profile_test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


def make_user_token(db: Session, email: str, role: UserRole) -> str:
    user = User(
        full_name=f"User {email}",
        email=email,
        password_hash=hash_password("SecurePassword123!"),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return create_access_token(subject=user.id, role=user.role.value, email=user.email)


# ==============================================================================
# 1. Profile Core Lifecycle & Permissions
# ==============================================================================

def test_profile_lifecycle(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "seeker1@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Get profile when none exists -> 404
    res_get_init = client.get("/api/v1/profile/me", headers=headers)
    assert res_get_init.status_code == 404

    # 2. Create profile -> 201
    create_payload = {
        "headline": "Full-Stack Engineer | React & FastAPI",
        "about": "Passionate developer with 3+ years experience building web systems.",
        "location": "San Francisco, CA",
        "city": "San Francisco",
        "state": "California",
        "country": "USA",
        "phone": "+1-555-0199",
        "github_url": "https://github.com/seeker1",
        "linkedin_url": "https://linkedin.com/in/seeker1",
    }
    res_create = client.post("/api/v1/profile", json=create_payload, headers=headers)
    assert res_create.status_code == 201
    data = res_create.json()
    assert data["headline"] == create_payload["headline"]
    assert data["location"] == "San Francisco, CA"
    assert "password_hash" not in str(data)

    # 3. Create duplicate profile -> 409
    res_dup = client.post("/api/v1/profile", json=create_payload, headers=headers)
    assert res_dup.status_code == 409

    # 4. Get own profile -> 200
    res_get = client.get("/api/v1/profile/me", headers=headers)
    assert res_get.status_code == 200
    assert res_get.json()["id"] == data["id"]
    assert res_get.json()["completion_percentage"] > 0

    # 5. Update own profile -> 200
    update_payload = {"headline": "Senior Full-Stack Engineer"}
    res_update = client.put("/api/v1/profile/me", json=update_payload, headers=headers)
    assert res_update.status_code == 200
    assert res_update.json()["headline"] == "Senior Full-Stack Engineer"

    # 6. Delete own profile -> 204
    res_del = client.delete("/api/v1/profile/me", headers=headers)
    assert res_del.status_code == 204

    # 7. Verify deleted -> 404
    res_verify = client.get("/api/v1/profile/me", headers=headers)
    assert res_verify.status_code == 404


def test_profile_role_authorization(client: TestClient, profile_test_db: Session):
    # Unauthenticated -> 401
    res_unauth = client.get("/api/v1/profile/me")
    assert res_unauth.status_code == 401

    # Recruiter -> 403 Forbidden
    recruiter_token = make_user_token(profile_test_db, "recruiter@corp.com", UserRole.RECRUITER)
    res_rec = client.get("/api/v1/profile/me", headers={"Authorization": f"Bearer {recruiter_token}"})
    assert res_rec.status_code == 403

    # Admin -> 403 Forbidden (Jobseeker profiles are candidate-exclusive)
    admin_token = make_user_token(profile_test_db, "admin@portal.com", UserRole.ADMIN)
    res_admin = client.get("/api/v1/profile/me", headers={"Authorization": f"Bearer {admin_token}"})
    assert res_admin.status_code == 403


# ==============================================================================
# 2. Skills Management
# ==============================================================================

def test_skills_crud_and_isolation(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "skills.dev@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}

    # Setup profile
    client.post("/api/v1/profile", json={"headline": "Python Dev"}, headers=headers)

    # 1. Add skill
    skill_payload = {
        "name": "Python",
        "proficiency_level": "EXPERT",
        "years_of_experience": 4.5,
    }
    res_add = client.post("/api/v1/profile/me/skills", json=skill_payload, headers=headers)
    assert res_add.status_code == 201
    skill_data = res_add.json()
    skill_id = skill_data["skill_id"]
    assert skill_data["skill"]["name"] == "Python"
    assert skill_data["proficiency_level"] == "EXPERT"
    assert skill_data["years_of_experience"] == 4.5

    # 2. Duplicate skill -> 409
    res_dup = client.post("/api/v1/profile/me/skills", json=skill_payload, headers=headers)
    assert res_dup.status_code == 409

    # 3. List skills -> 200
    res_list = client.get("/api/v1/profile/me/skills", headers=headers)
    assert res_list.status_code == 200
    assert len(res_list.json()) == 1

    # 4. Update skill -> 200
    res_update = client.put(
        f"/api/v1/profile/me/skills/{skill_id}",
        json={"years_of_experience": 5.0},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["years_of_experience"] == 5.0

    # 5. Delete skill -> 204
    res_del = client.delete(f"/api/v1/profile/me/skills/{skill_id}", headers=headers)
    assert res_del.status_code == 204

    # 6. Verify removed
    res_list2 = client.get("/api/v1/profile/me/skills", headers=headers)
    assert len(res_list2.json()) == 0


# ==============================================================================
# 3. Education Management
# ==============================================================================

def test_education_crud_and_validation(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "edu.dev@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/v1/profile", json={"headline": "Graduate"}, headers=headers)

    # 1. Invalid dates: start > end -> 422
    invalid_payload = {
        "institution": "Tech University",
        "degree": "B.S. Computer Science",
        "start_date": "2024-09-01",
        "end_date": "2020-05-01",
        "is_current": False,
    }
    res_invalid = client.post("/api/v1/profile/me/education", json=invalid_payload, headers=headers)
    assert res_invalid.status_code == 422

    # 2. Valid creation -> 201
    valid_payload = {
        "institution": "Tech University",
        "degree": "B.S. Computer Science",
        "field_of_study": "Software Engineering",
        "start_date": "2020-09-01",
        "end_date": "2024-05-01",
        "is_current": False,
        "grade": "3.9 GPA",
    }
    res_create = client.post("/api/v1/profile/me/education", json=valid_payload, headers=headers)
    assert res_create.status_code == 201
    edu_id = res_create.json()["id"]
    assert res_create.json()["institution"] == "Tech University"

    # 3. Update education -> 200
    res_update = client.put(
        f"/api/v1/profile/me/education/{edu_id}",
        json={"grade": "Summa Cum Laude (4.0 GPA)"},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["grade"] == "Summa Cum Laude (4.0 GPA)"

    # 4. Delete education -> 204
    res_del = client.delete(f"/api/v1/profile/me/education/{edu_id}", headers=headers)
    assert res_del.status_code == 204


# ==============================================================================
# 4. Work Experience Management
# ==============================================================================

def test_experience_crud_and_validation(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "exp.dev@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/v1/profile", json={"headline": "Worker"}, headers=headers)

    # 1. Invalid date ordering -> 422
    bad_exp = {
        "company_name": "Apex Tech",
        "job_title": "Software Developer",
        "employment_type": "FULL_TIME",
        "start_date": "2025-01-01",
        "end_date": "2022-01-01",
        "is_current": False,
    }
    assert client.post("/api/v1/profile/me/experience", json=bad_exp, headers=headers).status_code == 422

    # 2. Valid creation (Current position) -> 201
    good_exp = {
        "company_name": "Apex Tech",
        "job_title": "Software Developer",
        "employment_type": "FULL_TIME",
        "location": "Boston, MA",
        "start_date": "2023-01-01",
        "is_current": True,
        "description": "Building backend microservices.",
    }
    res_create = client.post("/api/v1/profile/me/experience", json=good_exp, headers=headers)
    assert res_create.status_code == 201
    exp_id = res_create.json()["id"]

    # 3. Update experience -> 200
    res_update = client.put(
        f"/api/v1/profile/me/experience/{exp_id}",
        json={"job_title": "Senior Software Developer"},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["job_title"] == "Senior Software Developer"

    # 4. Delete experience -> 204
    assert client.delete(f"/api/v1/profile/me/experience/{exp_id}", headers=headers).status_code == 204


# ==============================================================================
# 5. Project Management
# ==============================================================================

def test_projects_crud(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "proj.dev@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/v1/profile", json={"headline": "Creator"}, headers=headers)

    project_payload = {
        "title": "AI Job Matcher",
        "description": "NLP engine matching candidate skills with open positions.",
        "technologies": ["Python", "FastAPI", "React", "PostgreSQL"],
        "project_url": "https://aimatcher.demo",
        "github_url": "https://github.com/dev/aimatcher",
    }
    res_create = client.post("/api/v1/profile/me/projects", json=project_payload, headers=headers)
    assert res_create.status_code == 201
    proj_id = res_create.json()["id"]
    assert res_create.json()["technologies"] == ["Python", "FastAPI", "React", "PostgreSQL"]

    # Update project
    res_update = client.put(
        f"/api/v1/profile/me/projects/{proj_id}",
        json={"title": "Antigravity Matcher"},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["title"] == "Antigravity Matcher"

    # Delete project
    assert client.delete(f"/api/v1/profile/me/projects/{proj_id}", headers=headers).status_code == 204


# ==============================================================================
# 6. Certification Management
# ==============================================================================

def test_certifications_crud_and_validation(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "cert.dev@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/v1/profile", json={"headline": "Certified Pro"}, headers=headers)

    # 1. Invalid expiry date: expiry < issue -> 422
    bad_cert = {
        "name": "AWS Solutions Architect",
        "issuing_organization": "Amazon Web Services",
        "issue_date": "2024-01-01",
        "expiry_date": "2020-01-01",
    }
    assert client.post("/api/v1/profile/me/certifications", json=bad_cert, headers=headers).status_code == 422

    # 2. Valid creation -> 201
    good_cert = {
        "name": "AWS Solutions Architect",
        "issuing_organization": "Amazon Web Services",
        "issue_date": "2023-06-01",
        "expiry_date": "2026-06-01",
        "credential_id": "AWS-12345678",
        "credential_url": "https://aws.amazon.com/verification/AWS-12345678",
    }
    res_create = client.post("/api/v1/profile/me/certifications", json=good_cert, headers=headers)
    assert res_create.status_code == 201
    cert_id = res_create.json()["id"]

    # 3. Update certification
    res_update = client.put(
        f"/api/v1/profile/me/certifications/{cert_id}",
        json={"name": "AWS Certified Solutions Architect - Professional"},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert "Professional" in res_update.json()["name"]

    # 4. Delete certification
    assert client.delete(f"/api/v1/profile/me/certifications/{cert_id}", headers=headers).status_code == 204


# ==============================================================================
# 7. Profile Completion Calculation
# ==============================================================================

def test_profile_completion_progression(client: TestClient, profile_test_db: Session):
    token = make_user_token(profile_test_db, "complete.dev@example.com", UserRole.JOB_SEEKER)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Before creating profile -> completion is 0%
    res_comp0 = client.get("/api/v1/profile/me/completion", headers=headers)
    assert res_comp0.status_code == 200
    assert res_comp0.json()["completion_percentage"] == 0
    assert len(res_comp0.json()["missing_sections"]) == 10

    # 2. Create minimal profile with headline only -> 10%
    client.post("/api/v1/profile", json={"headline": "Software Engineer"}, headers=headers)
    res_comp1 = client.get("/api/v1/profile/me/completion", headers=headers)
    assert res_comp1.json()["completion_percentage"] == 10

    # 3. Update with about, location, basic phone, professional link
    client.put(
        "/api/v1/profile/me",
        json={
            "about": "Extensive experience in distributed systems.",
            "location": "New York, NY",
            "phone": "+1-555-0155",
            "github_url": "https://github.com/complete",
        },
        headers=headers,
    )
    # Headline(10) + About(10) + Location(10) + Basic(10) + Link(5) = 45%
    res_comp2 = client.get("/api/v1/profile/me/completion", headers=headers)
    assert res_comp2.json()["completion_percentage"] == 45

    # 4. Add Skill (+15%) -> 60%
    client.post(
        "/api/v1/profile/me/skills",
        json={"name": "TypeScript", "proficiency_level": "ADVANCED", "years_of_experience": 3.0},
        headers=headers,
    )
    assert client.get("/api/v1/profile/me/completion", headers=headers).json()["completion_percentage"] == 60

    # 5. Add Education (+15%) -> 75%
    client.post(
        "/api/v1/profile/me/education",
        json={
            "institution": "Columbia University",
            "degree": "B.S. in Computer Science",
            "start_date": "2018-09-01",
            "end_date": "2022-05-01",
        },
        headers=headers,
    )
    assert client.get("/api/v1/profile/me/completion", headers=headers).json()["completion_percentage"] == 75

    # 6. Add Work Experience (+15%) -> 90%
    client.post(
        "/api/v1/profile/me/experience",
        json={
            "company_name": "Bloomberg LP",
            "job_title": "Software Engineer",
            "start_date": "2022-06-01",
            "is_current": True,
        },
        headers=headers,
    )
    assert client.get("/api/v1/profile/me/completion", headers=headers).json()["completion_percentage"] == 90

    # 7. Add Project (+5%) -> 95%
    client.post(
        "/api/v1/profile/me/projects",
        json={"title": "Portfolio Site", "project_url": "https://portfolio.me"},
        headers=headers,
    )
    assert client.get("/api/v1/profile/me/completion", headers=headers).json()["completion_percentage"] == 95

    # 8. Add Certification (+5%) -> Reaches 100%!
    client.post(
        "/api/v1/profile/me/certifications",
        json={"name": "CKA Kubernetes", "issuing_organization": "CNCF", "issue_date": "2023-01-01"},
        headers=headers,
    )
    res_final = client.get("/api/v1/profile/me/completion", headers=headers)
    assert res_final.json()["completion_percentage"] == 100
    assert len(res_final.json()["missing_sections"]) == 0

    # Also check that GET /api/v1/profile/me returns 100%
    assert client.get("/api/v1/profile/me", headers=headers).json()["completion_percentage"] == 100


# ==============================================================================
# 8. Cross-User Data Isolation Security Test
# ==============================================================================

def test_cross_user_isolation(client: TestClient, profile_test_db: Session):
    token1 = make_user_token(profile_test_db, "user1@example.com", UserRole.JOB_SEEKER)
    token2 = make_user_token(profile_test_db, "user2@example.com", UserRole.JOB_SEEKER)

    # User 1 creates profile & education
    client.post("/api/v1/profile", json={"headline": "User 1 Headline"}, headers={"Authorization": f"Bearer {token1}"})
    res_edu1 = client.post(
        "/api/v1/profile/me/education",
        json={"institution": "User 1 College", "degree": "B.A.", "start_date": "2020-01-01"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    edu1_id = res_edu1.json()["id"]

    # User 2 creates profile
    client.post("/api/v1/profile", json={"headline": "User 2 Headline"}, headers={"Authorization": f"Bearer {token2}"})

    # User 2 tries to modify User 1's education -> 404 (Not found on User 2's profile)
    res_tamper = client.put(
        f"/api/v1/profile/me/education/{edu1_id}",
        json={"institution": "Tampered College"},
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert res_tamper.status_code == 404

    # User 2 tries to delete User 1's education -> 404
    res_tamper_del = client.delete(
        f"/api/v1/profile/me/education/{edu1_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert res_tamper_del.status_code == 404
