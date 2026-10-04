from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
import jwt
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.company import Company
from app.models.job import Job
from app.models.user import User, UserRole


@pytest.fixture(scope="function")
def auth_db():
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
def client(auth_db: Session):
    def override_get_db():
        try:
            yield auth_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


# ==============================================================================
# 1. Registration Tests
# ==============================================================================

def test_register_job_seeker_success(client: TestClient, auth_db: Session):
    payload = {
        "full_name": "Alice Seeker",
        "email": "alice@example.com",
        "password": "Password123!",
        "role": "JOB_SEEKER",
        "phone": "+1-555-0101",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["full_name"] == "Alice Seeker"
    assert data["role"] == "JOB_SEEKER"
    assert "password_hash" not in data
    assert "password" not in data

    # Verify in DB: password must be hashed, not plain
    user = auth_db.query(User).filter(User.email == "alice@example.com").first()
    assert user is not None
    assert user.password_hash != "Password123!"
    assert verify_password("Password123!", user.password_hash)


def test_register_duplicate_email(client: TestClient):
    payload = {
        "full_name": "Bob Duplicate",
        "email": "bob@example.com",
        "password": "SecurePassword1!",
        "role": "JOB_SEEKER",
    }
    res1 = client.post("/api/v1/auth/register", json=payload)
    assert res1.status_code == 201

    # Second registration with same email
    res2 = client.post("/api/v1/auth/register", json=payload)
    assert res2.status_code == 409
    assert "already exists" in res2.json()["detail"].lower()


def test_register_invalid_email(client: TestClient):
    payload = {
        "full_name": "Bad Email",
        "email": "not-an-email",
        "password": "SecurePassword1!",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


def test_register_weak_password(client: TestClient):
    payload = {
        "full_name": "Weak Pass",
        "email": "weak@example.com",
        "password": "short",  # Less than 8 chars
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


def test_register_admin_rejected(client: TestClient):
    payload = {
        "full_name": "Sneaky Admin",
        "email": "sneaky@example.com",
        "password": "SuperSecretPassword1!",
        "role": "ADMIN",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422
    assert "admin" in str(response.json()).lower()


def test_register_recruiter_with_company(client: TestClient, auth_db: Session):
    # Setup company
    company = Company(name="Acme Corp", location="San Francisco, CA")
    auth_db.add(company)
    auth_db.commit()
    auth_db.refresh(company)

    payload = {
        "full_name": "Recruiter Rob",
        "email": "rob@acme.com",
        "password": "RecruiterPass123!",
        "role": "RECRUITER",
        "company_id": company.id,
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    assert response.json()["company_id"] == company.id


def test_register_recruiter_invalid_company(client: TestClient):
    payload = {
        "full_name": "Recruiter Orphan",
        "email": "orphan@example.com",
        "password": "RecruiterPass123!",
        "role": "RECRUITER",
        "company_id": 999999,
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


# ==============================================================================
# 2. Password Hashing & Security Tests
# ==============================================================================

def test_password_hashing():
    raw_pass = "MySecretKey2026!"
    hashed = hash_password(raw_pass)
    assert hashed != raw_pass
    assert hashed.startswith("$argon2id$")
    assert verify_password(raw_pass, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


# ==============================================================================
# 3. Login Tests
# ==============================================================================

def test_login_success(client: TestClient, auth_db: Session):
    # Create active user
    user = User(
        full_name="Login Test",
        email="login.test@example.com",
        password_hash=hash_password("LoginPass123!"),
        role=UserRole.JOB_SEEKER,
        is_active=True,
    )
    auth_db.add(user)
    auth_db.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login.test@example.com", "password": "LoginPass123!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0
    assert data["user"]["email"] == "login.test@example.com"
    assert "password_hash" not in data["user"]


def test_login_invalid_password(client: TestClient, auth_db: Session):
    user = User(
        full_name="Wrong Pass User",
        email="wrong.pass@example.com",
        password_hash=hash_password("CorrectPass123!"),
        role=UserRole.JOB_SEEKER,
        is_active=True,
    )
    auth_db.add(user)
    auth_db.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "wrong.pass@example.com", "password": "BadPassword!"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_invalid_email(client: TestClient):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "AnyPassword123!"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_inactive_user(client: TestClient, auth_db: Session):
    user = User(
        full_name="Deactivated User",
        email="deactivated@example.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.JOB_SEEKER,
        is_active=False,
    )
    auth_db.add(user)
    auth_db.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "deactivated@example.com", "password": "Password123!"},
    )
    assert response.status_code == 403
    assert "deactivated" in response.json()["detail"].lower()


# ==============================================================================
# 4. JWT Validation & Current User Tests
# ==============================================================================

def test_get_current_user_valid_token(client: TestClient, auth_db: Session):
    user = User(
        full_name="Token User",
        email="token.user@example.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.JOB_SEEKER,
        is_active=True,
    )
    auth_db.add(user)
    auth_db.commit()
    auth_db.refresh(user)

    token = create_access_token(subject=user.id, role=user.role.value, email=user.email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user.id
    assert data["email"] == "token.user@example.com"
    assert "password_hash" not in data


def test_get_current_user_missing_token(client: TestClient):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_get_current_user_invalid_token(client: TestClient):
    headers = {"Authorization": "Bearer not-a-valid-token"}
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401


def test_get_current_user_expired_token(client: TestClient, auth_db: Session):
    user = User(
        full_name="Expired User",
        email="expired@example.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.JOB_SEEKER,
        is_active=True,
    )
    auth_db.add(user)
    auth_db.commit()
    auth_db.refresh(user)

    # Create expired token
    now = datetime.now(timezone.utc)
    expired_payload = {
        "sub": str(user.id),
        "role": user.role.value,
        "email": user.email,
        "type": "access",
        "iat": int((now - timedelta(hours=2)).timestamp()),
        "exp": int((now - timedelta(hours=1)).timestamp()),
    }
    expired_token = jwt.encode(expired_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    headers = {"Authorization": f"Bearer {expired_token}"}
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401


def test_logout(client: TestClient):
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 200
    assert "Logged out successfully" in response.json()["message"]


def test_refresh_token_flow(client: TestClient, auth_db: Session):
    user = User(
        full_name="Refresh User",
        email="refresh@example.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.JOB_SEEKER,
        is_active=True,
    )
    auth_db.add(user)
    auth_db.commit()
    auth_db.refresh(user)

    token = create_access_token(subject=user.id, role=user.role.value, email=user.email)
    response = client.post("/api/v1/auth/refresh", json={"refresh_token": token})
    assert response.status_code == 200
    assert "access_token" in response.json()


# ==============================================================================
# 5. Role-Based Authorization Tests
# ==============================================================================

def test_job_seeker_rejected_from_recruiter_endpoint(client: TestClient, auth_db: Session):
    # Job seeker user
    seeker = User(
        full_name="Job Seeker",
        email="seeker@example.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.JOB_SEEKER,
        is_active=True,
    )
    auth_db.add(seeker)
    auth_db.commit()
    auth_db.refresh(seeker)

    token = create_access_token(subject=seeker.id, role=seeker.role.value, email=seeker.email)
    headers = {"Authorization": f"Bearer {token}"}

    # Attempt to post a job
    job_payload = {
        "company_id": 1,
        "title": "Unauthorized Job",
        "description": "Seeker attempting to post.",
        "location": "Remote",
    }
    response = client.post("/api/v1/jobs", json=job_payload, headers=headers)
    assert response.status_code == 403


def test_recruiter_unauthorized_company_resource(client: TestClient, auth_db: Session):
    # Create two companies
    c1 = Company(name="Company Alpha", location="NYC")
    c2 = Company(name="Company Beta", location="LA")
    auth_db.add_all([c1, c2])
    auth_db.commit()
    auth_db.refresh(c1)
    auth_db.refresh(c2)

    # Recruiter affiliated with Company Alpha
    recruiter = User(
        full_name="Recruiter Alpha",
        email="recruiter@alpha.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.RECRUITER,
        company_id=c1.id,
        is_active=True,
    )
    auth_db.add(recruiter)
    auth_db.commit()
    auth_db.refresh(recruiter)

    token = create_access_token(subject=recruiter.id, role=recruiter.role.value, email=recruiter.email)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Attempt to post job for Company Beta (c2) -> Should fail 403
    job_payload = {
        "company_id": c2.id,
        "title": "Infiltrator Job",
        "description": "Posting for wrong company.",
        "location": "LA",
    }
    res_cross_post = client.post("/api/v1/jobs", json=job_payload, headers=headers)
    assert res_cross_post.status_code == 403

    # 2. Successfully post job for Company Alpha (c1) -> Should succeed 201
    valid_payload = {
        "company_id": c1.id,
        "title": "Alpha Engineer",
        "description": "Legitimate company opening.",
        "location": "NYC",
    }
    res_valid_post = client.post("/api/v1/jobs", json=valid_payload, headers=headers)
    assert res_valid_post.status_code == 201
    job_id = res_valid_post.json()["id"]

    # 3. Create a second recruiter affiliated with Company Beta
    recruiter2 = User(
        full_name="Recruiter Beta",
        email="recruiter@beta.com",
        password_hash=hash_password("Password123!"),
        role=UserRole.RECRUITER,
        company_id=c2.id,
        is_active=True,
    )
    auth_db.add(recruiter2)
    auth_db.commit()
    auth_db.refresh(recruiter2)

    token2 = create_access_token(subject=recruiter2.id, role=recruiter2.role.value, email=recruiter2.email)
    headers2 = {"Authorization": f"Bearer {token2}"}

    # Recruiter 2 attempts to modify Job 1 belonging to Company Alpha -> Should fail 403
    res_modify = client.put(f"/api/v1/jobs/{job_id}", json={"title": "Hacked Title"}, headers=headers2)
    assert res_modify.status_code == 403

    # Recruiter 2 attempts to delete Job 1 belonging to Company Alpha -> Should fail 403
    res_del = client.delete(f"/api/v1/jobs/{job_id}", headers=headers2)
    assert res_del.status_code == 403


def test_admin_access_allowed(client: TestClient, auth_db: Session):
    admin = User(
        full_name="Super Admin",
        email="admin@portal.internal",
        password_hash=hash_password("AdminSuperPass1!"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    auth_db.add(admin)
    auth_db.commit()
    auth_db.refresh(admin)

    token = create_access_token(subject=admin.id, role=admin.role.value, email=admin.email)
    headers = {"Authorization": f"Bearer {token}"}

    # Admin lists users
    response = client.get("/api/v1/users", headers=headers)
    assert response.status_code == 200
    assert response.json()["total"] >= 1
