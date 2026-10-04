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
def search_db():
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
def client(search_db: Session):
    def override_get_db():
        try:
            yield search_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


def make_user(db: Session, email: str, role: UserRole = UserRole.RECRUITER, company_id: int = None) -> User:
    user = User(
        full_name=f"User {role.value}",
        email=email,
        password_hash=hash_password("SearchPass123!"),
        role=role,
        company_id=company_id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_headers(user: User) -> dict:
    token = create_access_token(subject=user.id, role=user.role.value, email=user.email)
    return {"Authorization": f"Bearer {token}"}


def make_company(db: Session, name: str, location: str = "San Francisco, CA", city: str = "San Francisco", state: str = "CA", country: str = "USA") -> Company:
    company = Company(
        name=name,
        location=location,
        city=city,
        state=state,
        country=country,
        is_active=True,
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


# ==============================================================================
# Job Search & Advanced Filtering Tests
# ==============================================================================

def test_job_search_keywords_and_case_insensitivity(client: TestClient, search_db: Session):
    c1 = make_company(search_db, "Alpha AI", location="Boston, MA")
    c2 = make_company(search_db, "Beta Cloud", location="Austin, TX")
    rec1 = make_user(search_db, "r1@alpha.com", company_id=c1.id)
    rec2 = make_user(search_db, "r2@beta.com", company_id=c2.id)

    # Job 1: Python in title
    client.post(
        "/api/v1/jobs",
        json={"title": "Senior Python Architect", "description": "Distributed data backend systems.", "location": "Boston, MA", "employment_type": "FULL_TIME"},
        headers=auth_headers(rec1),
    )
    # Job 2: python in description only
    client.post(
        "/api/v1/jobs",
        json={"title": "Backend Systems Engineer", "description": "High performance microservices written in python and rust.", "location": "Austin, TX", "employment_type": "FULL_TIME"},
        headers=auth_headers(rec2),
    )
    # Job 3: Unrelated
    client.post(
        "/api/v1/jobs",
        json={"title": "UI Designer", "description": "Figma design system lead.", "location": "Remote", "employment_type": "CONTRACT"},
        headers=auth_headers(rec1),
    )

    # 1. Search keyword by title (case-insensitive)
    r1 = client.get("/api/v1/jobs?q=architect")
    assert r1.status_code == 200
    assert r1.json()["total"] == 1
    assert "Senior Python Architect" in r1.json()["items"][0]["title"]

    # 2. Search keyword by description (case-insensitive)
    r2 = client.get("/api/v1/jobs?q=RUST")
    assert r2.status_code == 200
    assert r2.json()["total"] == 1
    assert "Backend Systems Engineer" in r2.json()["items"][0]["title"]

    # 3. Case-insensitive "PYTHON" matches both Job 1 and Job 2
    r3 = client.get("/api/v1/jobs?q=PyThOn")
    assert r3.status_code == 200
    assert r3.json()["total"] == 2


def test_job_search_location_and_partial_matching(client: TestClient, search_db: Session):
    c1 = make_company(search_db, "Global Soft", location="Chennai, India", city="Chennai", state="Tamil Nadu", country="India")
    c2 = make_company(search_db, "Bangalore Cloud", location="Bangalore, India", city="Bangalore", state="Karnataka", country="India")
    rec1 = make_user(search_db, "rec1@global.com", company_id=c1.id)
    rec2 = make_user(search_db, "rec2@bcloud.com", company_id=c2.id)

    client.post(
        "/api/v1/jobs",
        json={"title": "Software Engineer", "description": "Full stack engineering.", "location": "Chennai, Tamil Nadu"},
        headers=auth_headers(rec1),
    )
    client.post(
        "/api/v1/jobs",
        json={"title": "DevOps Engineer", "description": "Kubernetes infrastructure.", "location": "Bangalore, Karnataka"},
        headers=auth_headers(rec2),
    )

    # 4. Exact/substring location match
    res_loc = client.get("/api/v1/jobs?location=Chennai")
    assert res_loc.status_code == 200
    assert res_loc.json()["total"] == 1
    assert "Chennai" in res_loc.json()["items"][0]["location"]

    # 5. Partial case-insensitive location match "chen"
    res_part = client.get("/api/v1/jobs?location=chen")
    assert res_part.status_code == 200
    assert res_part.json()["total"] == 1

    # City filter
    res_city = client.get("/api/v1/jobs?city=chennai")
    assert res_city.status_code == 200
    assert res_city.json()["total"] == 1


def test_job_search_employment_type_and_experience_level(client: TestClient, search_db: Session):
    c = make_company(search_db, "TalentHub")
    rec = make_user(search_db, "talent@hub.com", company_id=c.id)

    client.post(
        "/api/v1/jobs",
        json={"title": "Junior Go Developer", "description": "Golang backend services.", "location": "Remote", "employment_type": "FULL_TIME", "experience_level": "ENTRY"},
        headers=auth_headers(rec),
    )
    client.post(
        "/api/v1/jobs",
        json={"title": "Contract React Lead", "description": "Contract frontend lead.", "location": "Remote", "employment_type": "CONTRACT", "experience_level": "LEAD"},
        headers=auth_headers(rec),
    )

    # 6. Employment type filter (case-insensitive enum parsing)
    res_full = client.get("/api/v1/jobs?employment_type=full_time")
    assert res_full.status_code == 200
    assert res_full.json()["total"] == 1
    assert res_full.json()["items"][0]["employment_type"] == "FULL_TIME"

    # 7. Experience level filter (case-insensitive enum parsing)
    res_entry = client.get("/api/v1/jobs?experience_level=entry")
    assert res_entry.status_code == 200
    assert res_entry.json()["total"] == 1
    assert res_entry.json()["items"][0]["experience_level"] == "ENTRY"

    # Combined type and level
    res_combo = client.get("/api/v1/jobs?employment_type=CONTRACT&experience_level=LEAD")
    assert res_combo.status_code == 200
    assert res_combo.json()["total"] == 1


def test_job_search_company_filters(client: TestClient, search_db: Session):
    c1 = make_company(search_db, "Innovate Dynamics")
    c2 = make_company(search_db, "Quantum Logic")
    rec1 = make_user(search_db, "i1@innovate.com", company_id=c1.id)
    rec2 = make_user(search_db, "q1@quantum.com", company_id=c2.id)

    client.post(
        "/api/v1/jobs",
        json={"title": "Innovate Engineer", "description": "Dynamics role.", "location": "New York, NY"},
        headers=auth_headers(rec1),
    )
    client.post(
        "/api/v1/jobs",
        json={"title": "Quantum Engineer", "description": "Quantum computing role.", "location": "New York, NY"},
        headers=auth_headers(rec2),
    )

    # 8. Filter by company_id
    res_cid = client.get(f"/api/v1/jobs?company_id={c1.id}")
    assert res_cid.status_code == 200
    assert res_cid.json()["total"] == 1
    assert res_cid.json()["items"][0]["company"]["name"] == "Innovate Dynamics"

    # 9. Filter by company_name (case-insensitive substring)
    res_cname = client.get("/api/v1/jobs?company_name=quantum")
    assert res_cname.status_code == 200
    assert res_cname.json()["total"] == 1
    assert res_cname.json()["items"][0]["company"]["name"] == "Quantum Logic"


def test_job_search_salary_range_overlaps(client: TestClient, search_db: Session):
    c = make_company(search_db, "FinTech Solutions")
    rec = make_user(search_db, "pay@fintech.com", company_id=c.id)

    # Job A: 50,000 - 80,000
    client.post(
        "/api/v1/jobs",
        json={"title": "Mid Developer", "description": "Fintech payment APIs.", "location": "Remote", "salary_min": 50000, "salary_max": 80000},
        headers=auth_headers(rec),
    )
    # Job B: 90,000 - 130,000
    client.post(
        "/api/v1/jobs",
        json={"title": "Senior Developer", "description": "Fintech fraud detection.", "location": "Remote", "salary_min": 90000, "salary_max": 130000},
        headers=auth_headers(rec),
    )
    # Job C: 140,000 - 200,000
    client.post(
        "/api/v1/jobs",
        json={"title": "Staff Architect", "description": "Core trading engine.", "location": "Remote", "salary_min": 140000, "salary_max": 200000},
        headers=auth_headers(rec),
    )

    # 10. salary_min = 70,000 (Job A ceiling is 80k >= 70k; Job B ceiling 130k >= 70k; Job C 200k >= 70k -> all 3)
    res_min70 = client.get("/api/v1/jobs?salary_min=70000")
    assert res_min70.status_code == 200
    assert res_min70.json()["total"] == 3

    # salary_min = 100,000 (Job B 130k >= 100k, Job C 200k >= 100k -> 2 jobs)
    res_min100 = client.get("/api/v1/jobs?salary_min=100000")
    assert res_min100.status_code == 200
    assert res_min100.json()["total"] == 2

    # 11. salary_max = 85,000 (Job A min 50k <= 85k -> Job A only)
    res_max85 = client.get("/api/v1/jobs?salary_max=85000")
    assert res_max85.status_code == 200
    assert res_max85.json()["total"] == 1
    assert res_max85.json()["items"][0]["title"] == "Mid Developer"

    # 12. Combined salary range: salary_min=80,000 & salary_max=120,000 (Job A ceiling 80k satisfies min, but Job B [90k, 130k] overlaps directly)
    res_range = client.get("/api/v1/jobs?salary_min=80000&salary_max=120000")
    assert res_range.status_code == 200
    titles = [j["title"] for j in res_range.json()["items"]]
    assert "Mid Developer" in titles
    assert "Senior Developer" in titles
    assert "Staff Architect" not in titles


def test_job_search_multiple_filters_together(client: TestClient, search_db: Session):
    c = make_company(search_db, "Prime Cloud", location="Seattle, WA")
    rec = make_user(search_db, "prime@cloud.com", company_id=c.id)

    client.post(
        "/api/v1/jobs",
        json={
            "title": "Principal Python Cloud Engineer",
            "description": "AWS architecture with FastAPI microservices.",
            "location": "Seattle, WA",
            "employment_type": "FULL_TIME",
            "experience_level": "LEAD",
            "salary_min": 150000,
            "salary_max": 200000,
            "skills": ["Python", "AWS", "FastAPI"],
        },
        headers=auth_headers(rec),
    )
    client.post(
        "/api/v1/jobs",
        json={
            "title": "Junior Python Developer",
            "description": "Scripting and automated test writing.",
            "location": "Seattle, WA",
            "employment_type": "FULL_TIME",
            "experience_level": "ENTRY",
            "salary_min": 70000,
            "salary_max": 90000,
            "skills": ["Python"],
        },
        headers=auth_headers(rec),
    )

    # 13. Multiple filters together: q=python, location=Seattle, experience_level=LEAD, salary_min=140000
    res_multi = client.get("/api/v1/jobs?q=python&location=Seattle&experience_level=LEAD&salary_min=140000")
    assert res_multi.status_code == 200
    assert res_multi.json()["total"] == 1
    assert res_multi.json()["items"][0]["title"] == "Principal Python Cloud Engineer"


def test_job_search_sorting_and_pagination(client: TestClient, search_db: Session):
    c = make_company(search_db, "SortTech")
    rec = make_user(search_db, "sort@tech.com", company_id=c.id)

    # Post 5 jobs with distinct titles and salaries
    for i in range(1, 6):
        client.post(
            "/api/v1/jobs",
            json={
                "title": f"Job Position {chr(64 + i)}",
                "description": f"Detailed job posting number {i}.",
                "location": "Remote",
                "salary_min": i * 20000,
                "salary_max": i * 30000,
            },
            headers=auth_headers(rec),
        )

    # 14. Sorting newest (default)
    res_newest = client.get("/api/v1/jobs?sort_by=newest&sort_order=desc")
    assert res_newest.status_code == 200
    assert res_newest.json()["items"][0]["title"] == "Job Position E"

    # 15. Sorting oldest
    res_oldest = client.get("/api/v1/jobs?sort_by=oldest&sort_order=desc")
    assert res_oldest.status_code == 200
    assert res_oldest.json()["items"][0]["title"] == "Job Position A"

    # 16. Sorting by salary asc and desc
    res_sal_asc = client.get("/api/v1/jobs?sort_by=salary&sort_order=asc")
    assert res_sal_asc.status_code == 200
    assert res_sal_asc.json()["items"][0]["title"] == "Job Position A"

    res_sal_desc = client.get("/api/v1/jobs?sort_by=salary&sort_order=desc")
    assert res_sal_desc.status_code == 200
    assert res_sal_desc.json()["items"][0]["title"] == "Job Position E"

    # 17. Pagination
    res_p1 = client.get("/api/v1/jobs?page=1&page_size=2")
    assert res_p1.status_code == 200
    data_p1 = res_p1.json()
    assert len(data_p1["items"]) == 2
    assert data_p1["total"] == 5
    assert data_p1["total_pages"] == 3
    assert data_p1["pages"] == 3

    # 18. Page boundary behavior
    res_p3 = client.get("/api/v1/jobs?page=3&page_size=2")
    assert res_p3.status_code == 200
    assert len(res_p3.json()["items"]) == 1

    # Beyond total pages
    res_p4 = client.get("/api/v1/jobs?page=4&page_size=2")
    assert res_p4.status_code == 200
    assert len(res_p4.json()["items"]) == 0


def test_job_search_invalid_parameter_rejections(client: TestClient, search_db: Session):
    # 19. Invalid page rejected (page=0 -> 422)
    assert client.get("/api/v1/jobs?page=0").status_code == 422

    # 20. Invalid page_size rejected (page_size=101 -> 422)
    assert client.get("/api/v1/jobs?page_size=101").status_code == 422

    # 21. Invalid salary range rejected: negative salary
    assert client.get("/api/v1/jobs?salary_min=-10").status_code == 422
    assert client.get("/api/v1/jobs?salary_max=-50").status_code == 422

    # salary_min > salary_max -> 422
    res_cross = client.get("/api/v1/jobs?salary_min=100000&salary_max=50000")
    assert res_cross.status_code == 422
    assert "salary_min cannot be greater than salary_max" in res_cross.json()["detail"]

    # 22. Invalid enum rejected
    assert client.get("/api/v1/jobs?employment_type=SPACE_TOURISM").status_code == 422
    assert client.get("/api/v1/jobs?experience_level=WIZARD").status_code == 422

    # 23. Invalid sort field rejected
    assert client.get("/api/v1/jobs?sort_by=secret_column").status_code == 422
    assert client.get("/api/v1/jobs?sort_order=diagonal").status_code == 422


def test_public_search_excludes_drafts_and_inactive(client: TestClient, search_db: Session):
    c = make_company(search_db, "Secrecy Corp")
    rec = make_user(search_db, "sec@secrecy.com", company_id=c.id)

    # Published + Active
    client.post(
        "/api/v1/jobs",
        json={"title": "Public Active Job", "description": "Visible to candidates.", "location": "Remote", "is_published": True, "is_active": True},
        headers=auth_headers(rec),
    )
    # Draft (is_published=False)
    client.post(
        "/api/v1/jobs",
        json={"title": "Draft Secret Job", "description": "Not yet public.", "location": "Remote", "is_published": False, "is_active": True},
        headers=auth_headers(rec),
    )
    # Inactive (is_active=False)
    client.post(
        "/api/v1/jobs",
        json={"title": "Closed Legacy Job", "description": "Closed for submissions.", "location": "Remote", "is_published": True, "is_active": False},
        headers=auth_headers(rec),
    )

    # 24 & 25. Public search excludes drafts and inactive jobs
    res = client.get("/api/v1/jobs")
    assert res.status_code == 200
    items = res.json()["items"]
    assert len(items) == 1
    assert items[0]["title"] == "Public Active Job"

    # Searching by keyword for draft does not return it publicly
    res_draft_kw = client.get("/api/v1/jobs?q=Secret")
    assert res_draft_kw.status_code == 200
    assert res_draft_kw.json()["total"] == 0

    # Searching by keyword for closed job does not return it publicly
    res_closed_kw = client.get("/api/v1/jobs?q=Legacy")
    assert res_closed_kw.status_code == 200
    assert res_closed_kw.json()["total"] == 0


# ==============================================================================
# Internship Search & Advanced Filtering Tests
# ==============================================================================

def test_internship_search_and_filters(client: TestClient, search_db: Session):
    c1 = make_company(search_db, "Apex Labs", location="San Jose, CA")
    c2 = make_company(search_db, "Nordic Robotics", location="Stockholm, Sweden")
    rec1 = make_user(search_db, "apex@labs.com", company_id=c1.id)
    rec2 = make_user(search_db, "nordic@robot.com", company_id=c2.id)

    # Internship 1: Summer, $45/hr, San Jose
    client.post(
        "/api/v1/internships",
        json={
            "title": "Summer AI Research Intern",
            "description": "PyTorch deep learning vision models.",
            "location": "San Jose, CA",
            "duration": "12 Weeks",
            "internship_type": "SUMMER",
            "stipend": "$45/hr",
            "stipend_min": 45.0,
            "stipend_max": 45.0,
            "skills": ["PyTorch", "Python"],
        },
        headers=auth_headers(rec1),
    )

    # Internship 2: Remote, $30/hr
    client.post(
        "/api/v1/internships",
        json={
            "title": "Robotics Software Intern",
            "description": "ROS2 robotics trajectory planning.",
            "location": "Remote",
            "duration": "16 Weeks",
            "internship_type": "REMOTE",
            "stipend": "$30/hr",
            "stipend_min": 30.0,
            "stipend_max": 30.0,
            "skills": ["C++", "ROS"],
        },
        headers=auth_headers(rec2),
    )

    # Internship 3: Draft
    client.post(
        "/api/v1/internships",
        json={
            "title": "Draft Quantum Intern",
            "description": "Quantum circuit simulation.",
            "location": "Remote",
            "duration": "8 Weeks",
            "is_published": False,
        },
        headers=auth_headers(rec1),
    )

    # 26. Keyword search (q)
    r_q = client.get("/api/v1/internships?q=pytorch")
    assert r_q.status_code == 200
    assert r_q.json()["total"] == 1
    assert "Summer AI Research" in r_q.json()["items"][0]["title"]

    # 27. Location filtering
    r_loc = client.get("/api/v1/internships?location=San Jose")
    assert r_loc.status_code == 200
    assert r_loc.json()["total"] == 1

    # 28. Internship type filtering
    r_type = client.get("/api/v1/internships?internship_type=remote")
    assert r_type.status_code == 200
    assert r_type.json()["total"] == 1
    assert r_type.json()["items"][0]["internship_type"] == "REMOTE"

    # 29. Company filtering
    r_comp = client.get("/api/v1/internships?company_name=nordic")
    assert r_comp.status_code == 200
    assert r_comp.json()["total"] == 1

    # 30. Stipend minimum: stipend_min = 40 (only Internship 1 at $45 qualifies)
    r_stip_min = client.get("/api/v1/internships?stipend_min=40")
    assert r_stip_min.status_code == 200
    assert r_stip_min.json()["total"] == 1
    assert "Summer AI" in r_stip_min.json()["items"][0]["title"]

    # 31. Stipend maximum: stipend_max = 35 (only Internship 2 at $30 qualifies)
    r_stip_max = client.get("/api/v1/internships?stipend_max=35")
    assert r_stip_max.status_code == 200
    assert r_stip_max.json()["total"] == 1
    assert "Robotics" in r_stip_max.json()["items"][0]["title"]

    # 32. Combined filters
    r_comb = client.get("/api/v1/internships?q=research&location=San Jose&internship_type=SUMMER&stipend_min=40")
    assert r_comb.status_code == 200
    assert r_comb.json()["total"] == 1

    # 33. Sorting
    r_sort = client.get("/api/v1/internships?sort_by=stipend&sort_order=desc")
    assert r_sort.status_code == 200
    assert r_sort.json()["items"][0]["title"] == "Summer AI Research Intern"

    # 34. Pagination
    r_page = client.get("/api/v1/internships?page=1&page_size=1")
    assert r_page.status_code == 200
    assert len(r_page.json()["items"]) == 1
    assert r_page.json()["total"] == 2
    assert r_page.json()["total_pages"] == 2

    # 35. Invalid values: stipend_min > stipend_max -> 422
    assert client.get("/api/v1/internships?stipend_min=100&stipend_max=50").status_code == 422
    assert client.get("/api/v1/internships?internship_type=INVALID_COHORT").status_code == 422
    assert client.get("/api/v1/internships?sort_by=unknown_field").status_code == 422

    # 36 & 37. Public search excludes drafts and inactive
    r_all = client.get("/api/v1/internships")
    assert r_all.status_code == 200
    titles = [i["title"] for i in r_all.json()["items"]]
    assert "Draft Quantum Intern" not in titles
    assert len(titles) == 2
