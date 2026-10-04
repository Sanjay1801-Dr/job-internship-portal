import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.session import get_db
from app.main import app


@pytest.fixture(scope="function")
def api_test_db():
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
def client(api_test_db: Session):
    def override_get_db():
        try:
            yield api_test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


# ==============================================================================
# Health Endpoint Tests
# ==============================================================================

def test_v1_health_check(client: TestClient):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Job & Internship Portal API"
    assert "version" in data


# ==============================================================================
# Users API Tests
# ==============================================================================

def test_create_and_get_user(client: TestClient):
    payload = {
        "full_name": "Dev User",
        "email": "dev.user@example.com",
        "role": "JOB_SEEKER",
        "phone": "+1-555-0100",
    }
    # Create user
    res_create = client.post("/api/v1/users", json=payload)
    assert res_create.status_code == 201
    user_data = res_create.json()
    user_id = user_data["id"]
    assert user_data["email"] == "dev.user@example.com"
    assert user_data["role"] == "JOB_SEEKER"
    assert "password_hash" not in user_data  # Security: must not expose password_hash

    # Get by ID
    res_get = client.get(f"/api/v1/users/{user_id}")
    assert res_get.status_code == 200
    assert res_get.json()["id"] == user_id


def test_create_user_duplicate_email(client: TestClient):
    payload = {
        "full_name": "First User",
        "email": "unique@example.com",
        "role": "JOB_SEEKER",
    }
    res1 = client.post("/api/v1/users", json=payload)
    assert res1.status_code == 201

    # Second creation with same email
    res2 = client.post("/api/v1/users", json=payload)
    assert res2.status_code == 409
    assert "already exists" in res2.json()["detail"]


def test_list_users_pagination(client: TestClient):
    for i in range(5):
        client.post(
            "/api/v1/users",
            json={
                "full_name": f"User {i}",
                "email": f"user{i}@example.com",
                "role": "JOB_SEEKER",
            },
        )

    res = client.get("/api/v1/users?page=1&page_size=3")
    assert res.status_code == 200
    data = res.json()
    assert len(data["items"]) == 3
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["page_size"] == 3
    assert data["total_pages"] == 2


def test_get_user_not_found(client: TestClient):
    res = client.get("/api/v1/users/999999")
    assert res.status_code == 404


# ==============================================================================
# Companies API Tests
# ==============================================================================

def test_company_crud_lifecycle(client: TestClient):
    # 1. Create Company
    company_payload = {
        "name": "Starlight Cloud Inc.",
        "description": "Enterprise cloud services.",
        "website": "https://starlightcloud.com",
        "industry": "Cloud Computing",
        "company_size": "100-500",
        "location": "Seattle, WA",
    }
    res_create = client.post("/api/v1/companies", json=company_payload)
    assert res_create.status_code == 201
    created = res_create.json()
    company_id = created["id"]
    assert created["name"] == "Starlight Cloud Inc."

    # 2. Get Company
    res_get = client.get(f"/api/v1/companies/{company_id}")
    assert res_get.status_code == 200
    assert res_get.json()["id"] == company_id

    # 3. Update Company
    update_payload = {"location": "San Francisco, CA"}
    res_update = client.put(f"/api/v1/companies/{company_id}", json=update_payload)
    assert res_update.status_code == 200
    assert res_update.json()["location"] == "San Francisco, CA"

    # 4. List Companies
    res_list = client.get("/api/v1/companies?page=1&page_size=10")
    assert res_list.status_code == 200
    assert res_list.json()["total"] >= 1

    # 5. Delete Company
    res_delete = client.delete(f"/api/v1/companies/{company_id}")
    assert res_delete.status_code == 204

    # 6. Verify Deleted
    res_verify = client.get(f"/api/v1/companies/{company_id}")
    assert res_verify.status_code == 404


def test_company_not_found(client: TestClient):
    res = client.get("/api/v1/companies/8888")
    assert res.status_code == 404


# ==============================================================================
# Jobs API Tests
# ==============================================================================

def test_job_crud_and_filters(client: TestClient):
    # Create employer company
    comp_res = client.post(
        "/api/v1/companies",
        json={"name": "DevSolutions", "location": "Austin, TX"},
    )
    company_id = comp_res.json()["id"]

    # Create Job 1
    job1_payload = {
        "company_id": company_id,
        "title": "Senior Python Developer",
        "description": "Architect high-throughput APIs with FastAPI.",
        "location": "Austin, TX",
        "employment_type": "FULL_TIME",
        "experience_level": "SENIOR",
        "salary_min": 130000.0,
        "salary_max": 170000.0,
        "skills": ["Python", "FastAPI"],
        "is_active": True,
    }
    res_job1 = client.post("/api/v1/jobs", json=job1_payload)
    assert res_job1.status_code == 201
    job1_id = res_job1.json()["id"]

    # Create Job 2 (Remote Contract)
    job2_payload = {
        "company_id": company_id,
        "title": "Frontend React Engineer",
        "description": "Build interactive single page applications.",
        "location": "Remote",
        "employment_type": "CONTRACT",
        "experience_level": "MID",
        "skills": ["React", "Tailwind"],
        "is_active": True,
    }
    res_job2 = client.post("/api/v1/jobs", json=job2_payload)
    assert res_job2.status_code == 201

    # Filter by location (Austin)
    filter_loc = client.get("/api/v1/jobs?location=Austin")
    assert filter_loc.status_code == 200
    loc_items = filter_loc.json()["items"]
    assert len(loc_items) == 1
    assert loc_items[0]["title"] == "Senior Python Developer"

    # Filter by employment_type (CONTRACT)
    filter_type = client.get("/api/v1/jobs?employment_type=CONTRACT")
    assert filter_type.status_code == 200
    type_items = filter_type.json()["items"]
    assert len(type_items) == 1
    assert type_items[0]["title"] == "Frontend React Engineer"

    # Pagination test
    page_res = client.get("/api/v1/jobs?page=1&page_size=1")
    assert page_res.status_code == 200
    page_data = page_res.json()
    assert len(page_data["items"]) == 1
    assert page_data["total"] == 2
    assert page_data["total_pages"] == 2

    # Update Job 1
    res_up = client.put(f"/api/v1/jobs/{job1_id}", json={"is_active": False})
    assert res_up.status_code == 200
    assert res_up.json()["is_active"] is False

    # Delete Job 1
    res_del = client.delete(f"/api/v1/jobs/{job1_id}")
    assert res_del.status_code == 204

    # Verify not found
    res_get_del = client.get(f"/api/v1/jobs/{job1_id}")
    assert res_get_del.status_code == 404


def test_create_job_invalid_company(client: TestClient):
    payload = {
        "company_id": 999999,
        "title": "Orphan Job",
        "description": "Should fail because company doesn't exist.",
        "location": "Nowhere",
    }
    res = client.post("/api/v1/jobs", json=payload)
    assert res.status_code == 400
    assert "does not exist" in res.json()["detail"]


# ==============================================================================
# Internships API Tests
# ==============================================================================

def test_internship_crud_and_filters(client: TestClient):
    # Create employer company
    comp_res = client.post(
        "/api/v1/companies",
        json={"name": "Quantum AI Labs", "location": "Boston, MA"},
    )
    company_id = comp_res.json()["id"]

    # Create Internship
    intern_payload = {
        "company_id": company_id,
        "title": "Machine Learning Research Intern",
        "description": "Join research lab for deep learning experiments.",
        "location": "Boston, MA",
        "duration": "16 Weeks",
        "stipend": "$50/hr",
        "internship_type": "HYBRID",
        "skills": ["PyTorch", "Python"],
        "is_active": True,
    }
    res_create = client.post("/api/v1/internships", json=intern_payload)
    assert res_create.status_code == 201
    intern_id = res_create.json()["id"]

    # Get Internship
    res_get = client.get(f"/api/v1/internships/{intern_id}")
    assert res_get.status_code == 200
    assert res_get.json()["id"] == intern_id

    # Filter internships
    res_filter = client.get("/api/v1/internships?internship_type=HYBRID")
    assert res_filter.status_code == 200
    assert len(res_filter.json()["items"]) == 1

    # Update Internship
    res_up = client.put(f"/api/v1/internships/{intern_id}", json={"duration": "20 Weeks"})
    assert res_up.status_code == 200
    assert res_up.json()["duration"] == "20 Weeks"

    # Delete Internship
    res_del = client.delete(f"/api/v1/internships/{intern_id}")
    assert res_del.status_code == 204

    # Verify 404
    res_check = client.get(f"/api/v1/internships/{intern_id}")
    assert res_check.status_code == 404


def test_create_internship_invalid_company(client: TestClient):
    payload = {
        "company_id": 999999,
        "title": "Invalid Company Intern",
        "description": "Must fail due to non-existent company.",
        "location": "Boston",
        "duration": "12 Weeks",
    }
    res = client.post("/api/v1/internships", json=payload)
    assert res.status_code == 400
    assert "does not exist" in res.json()["detail"]
