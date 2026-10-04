import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.company import Company, CompanySize
from app.models.user import User, UserRole
from app.models.job import Job
from app.models.internship import Internship
from app.services.company_service import company_service


@pytest.fixture(scope="function")
def company_db():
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
def client(company_db: Session):
    def override_get_db():
        try:
            yield company_db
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
        full_name=f"Test {role.value}",
        email=email,
        password_hash=hash_password("SecurePass123!"),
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


# ==============================================================================
# Public Access Tests
# ==============================================================================

def test_public_company_list_and_pagination(client: TestClient, company_db: Session):
    # Seed 5 companies
    for i in range(1, 6):
        comp = Company(
            name=f"Public Corp {i}",
            industry="Software" if i % 2 == 0 else "Finance",
            city="New York" if i < 3 else "San Francisco",
            company_size="STARTUP",
            is_active=True,
        )
        company_db.add(comp)
    company_db.commit()

    # Public list
    res = client.get("/api/v1/companies?page=1&page_size=3")
    assert res.status_code == 200
    data = res.json()
    assert len(data["items"]) == 3
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["total_pages"] == 2


def test_public_company_filters(client: TestClient, company_db: Session):
    c1 = Company(
        name="Apex Health Technologies",
        industry="Healthcare",
        city="Boston",
        state="MA",
        country="USA",
        company_size="LARGE",
        is_active=True,
    )
    c2 = Company(
        name="Nova Robotics",
        industry="Hardware",
        city="Pittsburgh",
        state="PA",
        country="USA",
        company_size="STARTUP",
        is_active=False,
    )
    company_db.add_all([c1, c2])
    company_db.commit()

    # Filter by industry
    res_ind = client.get("/api/v1/companies?industry=healthcare")
    assert res_ind.status_code == 200
    items = res_ind.json()["items"]
    assert len(items) == 1
    assert items[0]["name"] == "Apex Health Technologies"

    # Filter by name substring
    res_name = client.get("/api/v1/companies?name=robotics")
    assert res_name.status_code == 200
    assert len(res_name.json()["items"]) == 1

    # Filter by city
    res_city = client.get("/api/v1/companies?city=Boston")
    assert res_city.status_code == 200
    assert len(res_city.json()["items"]) == 1

    # Filter by company_size
    res_size = client.get("/api/v1/companies?company_size=STARTUP")
    assert res_size.status_code == 200
    assert len(res_size.json()["items"]) == 1

    # Filter by is_active
    res_active = client.get("/api/v1/companies?is_active=true")
    assert res_active.status_code == 200
    assert all(c["is_active"] is True for c in res_active.json()["items"])


def test_public_company_details(client: TestClient, company_db: Session):
    company = Company(
        name="Quantum Analytics",
        legal_name="Quantum Analytics LLC",
        description="Pioneering quantum data science.",
        website="https://quantum.example.com",
        industry="Data Science",
        company_size="MEDIUM",
        founded_year=2021,
        location="Austin, TX",
        city="Austin",
        state="TX",
        country="USA",
        email="contact@quantum.example.com",
        phone="+1-512-555-0199",
        logo_url="https://quantum.example.com/logo.png",
        linkedin_url="https://linkedin.com/company/quantumanalytics",
        github_url="https://github.com/quantumanalytics",
        twitter_url="https://x.com/quantumanalytics",
        is_active=True,
    )
    company_db.add(company)
    company_db.commit()
    company_db.refresh(company)

    res = client.get(f"/api/v1/companies/{company.id}")
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "Quantum Analytics"
    assert data["legal_name"] == "Quantum Analytics LLC"
    assert data["website"] == "https://quantum.example.com"
    assert data["founded_year"] == 2021
    assert "password_hash" not in data


# ==============================================================================
# Recruiter Company Lifecycle Tests
# ==============================================================================

def test_recruiter_company_creation_and_association(client: TestClient, company_db: Session):
    recruiter = make_user(company_db, "recruiter1@hiring.com", role=UserRole.RECRUITER)
    headers = auth_headers(recruiter)

    # Initially has no company
    res_me_init = client.get("/api/v1/companies/me", headers=headers)
    assert res_me_init.status_code == 404

    payload = {
        "name": "CloudScale Systems",
        "description": "Next-gen distributed infrastructure.",
        "website": "https://cloudscale.io",
        "industry": "Cloud Computing",
        "company_size": "MEDIUM",
        "founded_year": 2019,
        "location": "Seattle, WA",
        "city": "Seattle",
        "state": "WA",
        "country": "USA",
        "email": "careers@cloudscale.io",
        "logo_url": "https://cloudscale.io/assets/logo.png",
    }
    res_create = client.post("/api/v1/companies", json=payload, headers=headers)
    assert res_create.status_code == 201
    created_comp = res_create.json()
    assert created_comp["name"] == "CloudScale Systems"

    # Verify recruiter is now associated
    company_db.refresh(recruiter)
    assert recruiter.company_id == created_comp["id"]

    # Verify GET /api/v1/companies/me returns the company
    res_me = client.get("/api/v1/companies/me", headers=headers)
    assert res_me.status_code == 200
    assert res_me.json()["id"] == created_comp["id"]
    assert res_me.json()["name"] == "CloudScale Systems"


def test_recruiter_cannot_create_second_company(client: TestClient, company_db: Session):
    recruiter = make_user(company_db, "recruiter2@hiring.com", role=UserRole.RECRUITER)
    headers = auth_headers(recruiter)

    # First company
    client.post(
        "/api/v1/companies",
        json={"name": "First Company Corp"},
        headers=headers,
    )

    # Attempt second company
    res2 = client.post(
        "/api/v1/companies",
        json={"name": "Second Company Corp"},
        headers=headers,
    )
    assert res2.status_code == 409
    assert "already associated" in res2.json()["detail"]


def test_recruiter_update_own_company(client: TestClient, company_db: Session):
    recruiter = make_user(company_db, "recruiter3@hiring.com", role=UserRole.RECRUITER)
    headers = auth_headers(recruiter)

    create_res = client.post(
        "/api/v1/companies",
        json={"name": "Alpha Solutions", "location": "Dallas, TX"},
        headers=headers,
    )
    comp_id = create_res.json()["id"]

    # Update via PUT /companies/me
    update_payload = {
        "description": "Updated corporate mission statement.",
        "location": "Plano, TX",
        "website": "https://alphasolutions.com",
    }
    res_update_me = client.put("/api/v1/companies/me", json=update_payload, headers=headers)
    assert res_update_me.status_code == 200
    data = res_update_me.json()
    assert data["description"] == "Updated corporate mission statement."
    assert data["location"] == "Plano, TX"
    assert data["website"] == "https://alphasolutions.com"

    # Update via PUT /companies/{comp_id}
    res_update_id = client.put(
        f"/api/v1/companies/{comp_id}",
        json={"city": "Plano"},
        headers=headers,
    )
    assert res_update_id.status_code == 200
    assert res_update_id.json()["city"] == "Plano"


def test_recruiter_cross_company_isolation(client: TestClient, company_db: Session):
    # Recruiter A at Company A
    r_a = make_user(company_db, "recruiter_a@hiring.com", role=UserRole.RECRUITER)
    headers_a = auth_headers(r_a)
    res_a = client.post("/api/v1/companies", json={"name": "Company A"}, headers=headers_a)
    comp_a_id = res_a.json()["id"]

    # Recruiter B at Company B
    r_b = make_user(company_db, "recruiter_b@hiring.com", role=UserRole.RECRUITER)
    headers_b = auth_headers(r_b)
    res_b = client.post("/api/v1/companies", json={"name": "Company B"}, headers=headers_b)
    comp_b_id = res_b.json()["id"]

    # Recruiter A attempts to modify Company B -> 403
    res_mod = client.put(
        f"/api/v1/companies/{comp_b_id}",
        json={"name": "Hacked Company B"},
        headers=headers_a,
    )
    assert res_mod.status_code == 403

    # Recruiter A attempts to delete Company B -> 403
    res_del = client.delete(f"/api/v1/companies/{comp_b_id}", headers=headers_a)
    assert res_del.status_code == 403


# ==============================================================================
# Jobseeker Permission Tests
# ==============================================================================

def test_jobseeker_permissions(client: TestClient, company_db: Session):
    seeker = make_user(company_db, "seeker@applicant.com", role=UserRole.JOB_SEEKER)
    headers = auth_headers(seeker)

    # Jobseeker can view public list
    res_list = client.get("/api/v1/companies", headers=headers)
    assert res_list.status_code == 200

    # Jobseeker cannot access /companies/me
    res_me = client.get("/api/v1/companies/me", headers=headers)
    assert res_me.status_code == 403

    # Jobseeker cannot create company
    res_create = client.post(
        "/api/v1/companies",
        json={"name": "Seeker Fake Company"},
        headers=headers,
    )
    assert res_create.status_code == 403

    # Create dummy company as admin
    admin = make_user(company_db, "admin1@portal.com", role=UserRole.ADMIN)
    res_admin_comp = client.post(
        "/api/v1/companies",
        json={"name": "Target Company"},
        headers=auth_headers(admin),
    )
    target_id = res_admin_comp.json()["id"]

    # Jobseeker cannot update company
    res_update = client.put(
        f"/api/v1/companies/{target_id}",
        json={"name": "Seeker Renamed"},
        headers=headers,
    )
    assert res_update.status_code == 403

    # Jobseeker cannot delete company
    res_del = client.delete(f"/api/v1/companies/{target_id}", headers=headers)
    assert res_del.status_code == 403


# ==============================================================================
# Admin Privileges Tests
# ==============================================================================

def test_admin_company_management(client: TestClient, company_db: Session):
    admin = make_user(company_db, "admin2@portal.com", role=UserRole.ADMIN)
    headers = auth_headers(admin)

    # Admin creates company
    res_create = client.post(
        "/api/v1/companies",
        json={"name": "Global Enterprise Hub", "location": "Chicago, IL"},
        headers=headers,
    )
    assert res_create.status_code == 201
    comp_id = res_create.json()["id"]

    # Admin updates company
    res_update = client.put(
        f"/api/v1/companies/{comp_id}",
        json={"is_active": False, "industry": "Logistics"},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["is_active"] is False

    # Admin deletes company
    res_del = client.delete(f"/api/v1/companies/{comp_id}", headers=headers)
    assert res_del.status_code == 204

    # Verify deleted
    res_verify = client.get(f"/api/v1/companies/{comp_id}")
    assert res_verify.status_code == 404


# ==============================================================================
# Validation Tests
# ==============================================================================

def test_company_validation_rules(client: TestClient, company_db: Session):
    admin = make_user(company_db, "admin_validator@portal.com", role=UserRole.ADMIN)
    headers = auth_headers(admin)

    # Empty / too short name
    res_short = client.post("/api/v1/companies", json={"name": "A"}, headers=headers)
    assert res_short.status_code == 422

    # Invalid website URL
    res_bad_url = client.post(
        "/api/v1/companies",
        json={"name": "Bad URL Corp", "website": "not-a-valid-url"},
        headers=headers,
    )
    assert res_bad_url.status_code == 422

    # Invalid logo URL
    res_bad_logo = client.post(
        "/api/v1/companies",
        json={"name": "Bad Logo Corp", "logo_url": "ftp://badlogo"},
        headers=headers,
    )
    assert res_bad_logo.status_code == 422

    # Invalid email
    res_bad_email = client.post(
        "/api/v1/companies",
        json={"name": "Bad Email Corp", "email": "not-an-email"},
        headers=headers,
    )
    assert res_bad_email.status_code == 422

    # Invalid founded year (future year)
    future_year = datetime.now().year + 5
    res_future_yr = client.post(
        "/api/v1/companies",
        json={"name": "Future Corp", "founded_year": future_year},
        headers=headers,
    )
    assert res_future_yr.status_code == 422

    # Invalid company size
    res_bad_size = client.post(
        "/api/v1/companies",
        json={"name": "Bad Size Corp", "company_size": "INVALID_SIZE_TIER"},
        headers=headers,
    )
    assert res_bad_size.status_code == 422

    # Duplicate company name
    client.post(
        "/api/v1/companies",
        json={"name": "Unique Name Corp"},
        headers=headers,
    )
    res_dup = client.post(
        "/api/v1/companies",
        json={"name": "Unique Name Corp"},
        headers=headers,
    )
    assert res_dup.status_code == 409


# ==============================================================================
# Profile Completion & Summary Tests
# ==============================================================================

def test_company_completion_progression(client: TestClient, company_db: Session):
    recruiter = make_user(company_db, "recruiter_comp@portal.com", role=UserRole.RECRUITER)
    headers = auth_headers(recruiter)

    # 1. Bare minimal profile (Only Name)
    res_c1 = client.post("/api/v1/companies", json={"name": "Baseline Corp"}, headers=headers)
    assert res_c1.status_code == 201

    res_comp1 = client.get("/api/v1/companies/me/completion", headers=headers)
    assert res_comp1.status_code == 200
    data1 = res_comp1.json()
    assert data1["percentage"] == 15  # Name is 15%
    assert "Company Name" in data1["completed_sections"]
    assert "Description" in data1["missing_sections"]

    # 2. Add Description (15%) + Industry (10%) + Company Size (10%)
    client.put(
        "/api/v1/companies/me",
        json={
            "description": "Building sustainable energy grid software.",
            "industry": "CleanTech",
            "company_size": "MEDIUM",
        },
        headers=headers,
    )
    res_comp2 = client.get("/api/v1/companies/me/completion", headers=headers)
    data2 = res_comp2.json()
    assert data2["percentage"] == 50  # 15 + 15 + 10 + 10 = 50%

    # 3. Add Location (10%) + Website (10%) + Contact Info (10%)
    client.put(
        "/api/v1/companies/me",
        json={
            "location": "Boulder, CO",
            "website": "https://baselineclean.io",
            "email": "info@baselineclean.io",
        },
        headers=headers,
    )
    res_comp3 = client.get("/api/v1/companies/me/completion", headers=headers)
    data3 = res_comp3.json()
    assert data3["percentage"] == 80  # 50 + 10 + 10 + 10 = 80%

    # 4. Complete all remaining sections: Logo (10%), Founded Year (5%), Social Links (5%)
    client.put(
        "/api/v1/companies/me",
        json={
            "logo_url": "https://baselineclean.io/logo.png",
            "founded_year": 2020,
            "linkedin_url": "https://linkedin.com/company/baselineclean",
        },
        headers=headers,
    )
    res_comp4 = client.get("/api/v1/companies/me/completion", headers=headers)
    data4 = res_comp4.json()
    assert data4["percentage"] == 100
    assert len(data4["missing_sections"]) == 0


def test_company_summary_dashboard(client: TestClient, company_db: Session):
    recruiter = make_user(company_db, "recruiter_summary@portal.com", role=UserRole.RECRUITER)
    headers = auth_headers(recruiter)

    res_c = client.post(
        "/api/v1/companies",
        json={"name": "Summary Corp", "industry": "DevTools"},
        headers=headers,
    )
    comp_id = res_c.json()["id"]

    # Seed 1 job and 1 internship
    job = Job(
        company_id=comp_id,
        title="Backend Engineer",
        description="Write FastAPI services.",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="MID",
        is_active=True,
    )
    internship = Internship(
        company_id=comp_id,
        title="Python Intern",
        description="Learn backend development.",
        location="Remote",
        duration="3 Months",
        is_active=True,
    )
    company_db.add_all([job, internship])
    company_db.commit()

    res_summary = client.get("/api/v1/companies/me/summary", headers=headers)
    assert res_summary.status_code == 200
    sum_data = res_summary.json()
    assert sum_data["name"] == "Summary Corp"
    assert sum_data["total_jobs"] == 1
    assert sum_data["total_internships"] == 1
    assert sum_data["total_recruiters"] == 1
    assert "profile_completion" in sum_data
    assert sum_data["profile_completion"]["percentage"] > 0
