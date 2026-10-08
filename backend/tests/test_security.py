import io
import time
import zipfile
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.rate_limiter import InProcessRateLimiter
from app.core.security import hash_password, create_access_token
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.application import Application, ApplicationStatus
from app.models.company import Company
from app.models.job import Job
from app.models.notification import Notification, NotificationType
from app.models.notification_preference import NotificationPreference
from app.models.resume import Resume
from app.models.user import User, UserRole
from app.services.email_service import email_service
from app.services.job_service import job_service
from app.services.resume_service import resume_service


# ==============================================================================
# Fixtures & Test Setup
# ==============================================================================

@pytest.fixture(scope="function")
def sec_db():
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
def client(sec_db: Session):
    def override_get_db():
        try:
            yield sec_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app, raise_server_exceptions=False)
    yield test_client
    app.dependency_overrides.clear()


# ==============================================================================
# Helpers
# ==============================================================================

def create_user(
    db: Session,
    email: str,
    role: UserRole = UserRole.JOB_SEEKER,
    is_active: bool = True,
    company_id: Optional[int] = None,
    password: str = "SecurePass123!",
) -> User:
    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=f"User {email.split('@')[0]}",
        role=role,
        is_active=is_active,
        company_id=company_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_headers(user: User) -> dict:
    token = create_access_token(subject=user.id, role=user.role.value, email=user.email)
    return {"Authorization": f"Bearer {token}"}


def make_fake_pdf() -> bytes:
    return b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"


def make_fake_docx() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", b'<?xml version="1.0" encoding="UTF-8"?><Types></Types>')
        zf.writestr("word/document.xml", b'<?xml version="1.0" encoding="UTF-8"?><w:document></w:document>')
    return buffer.getvalue()


# ==============================================================================
# 1. AUTHENTICATION HARDENING TESTS
# ==============================================================================

def test_auth_missing_token_returns_401(client: TestClient):
    """Protected endpoints must reject requests lacking Authorization header."""
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401
    assert "not provided" in res.json().get("detail", "").lower() or "not authenticated" in res.json().get("detail", "").lower()


def test_auth_malformed_token_format_returns_401(client: TestClient):
    """Malformed bearer tokens must return 401 Unauthorized."""
    res = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-valid-jwt"})
    assert res.status_code == 401


def test_auth_invalid_signature_returns_401(client: TestClient, sec_db: Session):
    """Tokens signed with a forged or untrusted secret must be rejected."""
    user = create_user(sec_db, "user_sig@example.com")
    fake_token = jwt.encode(
        {"sub": str(user.id), "type": "access", "role": user.role.value, "exp": datetime.now(timezone.utc) + timedelta(minutes=15)},
        "completely_wrong_secret_key_12345",
        algorithm="HS256",
    )
    res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {fake_token}"})
    assert res.status_code == 401


def test_auth_expired_token_returns_401(client: TestClient, sec_db: Session):
    """Expired tokens must immediately return 401."""
    user = create_user(sec_db, "user_exp@example.com")
    expired_token = jwt.encode(
        {"sub": str(user.id), "type": "access", "role": user.role.value, "exp": datetime.now(timezone.utc) - timedelta(minutes=10)},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert res.status_code == 401
    assert "token" in res.json().get("detail", "").lower()


def test_auth_deactivated_account_cannot_access_apis(client: TestClient, sec_db: Session):
    """Deactivated accounts must be blocked from authenticating even with an active JWT."""
    user = create_user(sec_db, "deactivated@example.com", is_active=False)
    headers = auth_headers(user)
    res = client.get("/api/v1/auth/me", headers=headers)
    assert res.status_code == 403
    assert "deactivated" in res.json().get("detail", "").lower()


def test_auth_password_hash_never_exposed_in_me_or_login(client: TestClient, sec_db: Session):
    """Ensure password hashes are never leaked in authentication responses."""
    user = create_user(sec_db, "hash_leak_test@example.com")
    
    # Check login response
    res_login = client.post("/api/v1/auth/login", json={"email": user.email, "password": "SecurePass123!"})
    assert res_login.status_code == 200
    assert "hashed_password" not in res_login.text
    assert "password_hash" not in res_login.text

    # Check /me response
    res_me = client.get("/api/v1/auth/me", headers=auth_headers(user))
    assert res_me.status_code == 200
    assert "hashed_password" not in res_me.text
    assert "password_hash" not in res_me.text


def test_auth_invalid_credentials_returns_generic_401(client: TestClient):
    """Login failures must return a generic 401 to prevent account enumeration."""
    res = client.post("/api/v1/auth/login", json={"email": "nonexistent@example.com", "password": "AnyPassword1!"})
    assert res.status_code == 401
    assert "invalid email or password" in res.json().get("detail", "").lower()


def test_auth_role_restriction_jobseeker_blocked_from_recruiter_endpoint(client: TestClient, sec_db: Session):
    """Jobseeker role must not access recruiter-only endpoints."""
    candidate = create_user(sec_db, "candidate_role_check@example.com", role=UserRole.JOB_SEEKER)
    res = client.get("/api/v1/companies/me", headers=auth_headers(candidate))
    assert res.status_code == 403


# ==============================================================================
# 2. AUTHORIZATION & IDOR PROTECTION TESTS
# ==============================================================================

def test_idor_jobseeker_cannot_view_another_user_details(client: TestClient, sec_db: Session):
    """Candidate A cannot query another user's account details via /users/{user_id}."""
    user_a = create_user(sec_db, "cand_a@example.com")
    user_b = create_user(sec_db, "cand_b@example.com")

    res = client.get(f"/api/v1/users/{user_b.id}", headers=auth_headers(user_a))
    assert res.status_code == 403
    assert "authorized" in res.json().get("detail", "").lower()


def test_idor_admin_can_view_any_user_details(client: TestClient, sec_db: Session):
    """Admin has legitimate oversight to view user details without password leak."""
    admin = create_user(sec_db, "admin_user@example.com", role=UserRole.ADMIN)
    user_b = create_user(sec_db, "target_user@example.com")

    res = client.get(f"/api/v1/users/{user_b.id}", headers=auth_headers(admin))
    assert res.status_code == 200
    assert res.json()["email"] == user_b.email
    assert "hashed_password" not in res.json()
    assert "password_hash" not in res.json()


def test_idor_jobseeker_cannot_access_another_candidate_resumes(client: TestClient, sec_db: Session):
    """Candidate A cannot access Candidate B's resume metadata."""
    cand_a = create_user(sec_db, "cand_resume_a@example.com")
    cand_b = create_user(sec_db, "cand_resume_b@example.com")

    resume_b = Resume(
        user_id=cand_b.id,
        original_filename="cand_b.pdf",
        storage_path="test/storage/b.pdf",
        file_size=1024,
        mime_type="application/pdf",
        file_extension=".pdf",
    )
    sec_db.add(resume_b)
    sec_db.commit()

    res = client.get(f"/api/v1/resumes/{resume_b.id}", headers=auth_headers(cand_a))
    assert res.status_code == 403


def test_idor_jobseeker_cannot_download_another_candidate_resume(client: TestClient, sec_db: Session):
    """Candidate A cannot download Candidate B's resume file."""
    cand_a = create_user(sec_db, "cand_dl_a@example.com")
    cand_b = create_user(sec_db, "cand_dl_b@example.com")

    resume_b = Resume(
        user_id=cand_b.id,
        original_filename="cand_b.pdf",
        storage_path="test/storage/b.pdf",
        file_size=1024,
        mime_type="application/pdf",
        file_extension=".pdf",
    )
    sec_db.add(resume_b)
    sec_db.commit()

    res = client.get(f"/api/v1/resumes/{resume_b.id}/download", headers=auth_headers(cand_a))
    assert res.status_code == 403


def test_idor_jobseeker_cannot_view_another_candidate_application(client: TestClient, sec_db: Session):
    """Candidate A cannot inspect Candidate B's job application."""
    cand_a = create_user(sec_db, "cand_app_a@example.com")
    cand_b = create_user(sec_db, "cand_app_b@example.com")
    company = Company(name="Test Co", location="Remote", is_active=True)
    sec_db.add(company)
    sec_db.commit()

    job = Job(company_id=company.id, title="Engineer", description="Valid description here", location="Remote", is_active=True, is_published=True)
    sec_db.add(job)
    sec_db.commit()

    app_b = Application(user_id=cand_b.id, job_id=job.id, status=ApplicationStatus.SUBMITTED)
    sec_db.add(app_b)
    sec_db.commit()

    res = client.get(f"/api/v1/applications/{app_b.id}", headers=auth_headers(cand_a))
    assert res.status_code == 403


def test_idor_jobseeker_cannot_withdraw_another_candidate_application(client: TestClient, sec_db: Session):
    """Candidate A cannot withdraw Candidate B's application."""
    cand_a = create_user(sec_db, "cand_with_a@example.com")
    cand_b = create_user(sec_db, "cand_with_b@example.com")
    company = Company(name="Co Test", location="Remote", is_active=True)
    sec_db.add(company)
    sec_db.commit()

    job = Job(company_id=company.id, title="Analyst", description="Valid description here", location="Remote", is_active=True, is_published=True)
    sec_db.add(job)
    sec_db.commit()

    app_b = Application(user_id=cand_b.id, job_id=job.id, status=ApplicationStatus.SUBMITTED)
    sec_db.add(app_b)
    sec_db.commit()

    res = client.post(f"/api/v1/applications/{app_b.id}/withdraw", headers=auth_headers(cand_a))
    assert res.status_code == 403


def test_idor_recruiter_cannot_view_another_company_applications(client: TestClient, sec_db: Session):
    """Recruiter A cannot view candidate applications submitted to Company B."""
    comp_a = Company(name="Company A", location="NY", is_active=True)
    comp_b = Company(name="Company B", location="SF", is_active=True)
    sec_db.add_all([comp_a, comp_b])
    sec_db.commit()

    rec_a = create_user(sec_db, "rec_a@comp-a.com", role=UserRole.RECRUITER, company_id=comp_a.id)
    cand = create_user(sec_db, "applicant@example.com")

    job_b = Job(company_id=comp_b.id, title="Designer", description="Valid description here", location="Remote", is_active=True, is_published=True)
    sec_db.add(job_b)
    sec_db.commit()

    app_b = Application(user_id=cand.id, job_id=job_b.id, status=ApplicationStatus.SUBMITTED)
    sec_db.add(app_b)
    sec_db.commit()

    res = client.get(f"/api/v1/applications/{app_b.id}", headers=auth_headers(rec_a))
    assert res.status_code == 403


def test_idor_recruiter_cannot_update_another_company_posting(client: TestClient, sec_db: Session):
    """Recruiter A cannot modify or delete jobs belonging to Company B."""
    comp_a = Company(name="Comp A", location="NY", is_active=True)
    comp_b = Company(name="Comp B", location="SF", is_active=True)
    sec_db.add_all([comp_a, comp_b])
    sec_db.commit()

    rec_a = create_user(sec_db, "recruiter_a@company-a.com", role=UserRole.RECRUITER, company_id=comp_a.id)
    job_b = Job(company_id=comp_b.id, title="Original Job", description="Valid description here", location="Remote", is_active=True, is_published=True)
    sec_db.add(job_b)
    sec_db.commit()

    res = client.put(
        f"/api/v1/jobs/{job_b.id}",
        headers=auth_headers(rec_a),
        json={"title": "Hacked Title", "description": "Valid description long enough", "location": "Remote"},
    )
    assert res.status_code == 403


def test_idor_recruiter_cannot_update_another_company_profile(client: TestClient, sec_db: Session):
    """Recruiter A cannot edit details of Company B."""
    comp_a = Company(name="Comp Alpha", location="NY", is_active=True)
    comp_b = Company(name="Comp Beta", location="SF", is_active=True)
    sec_db.add_all([comp_a, comp_b])
    sec_db.commit()

    rec_a = create_user(sec_db, "recruiter_alpha@alpha.com", role=UserRole.RECRUITER, company_id=comp_a.id)

    res = client.put(
        f"/api/v1/companies/{comp_b.id}",
        headers=auth_headers(rec_a),
        json={"name": "Attacker Hijack", "location": "Nowhere"},
    )
    assert res.status_code == 403


def test_idor_candidate_cannot_access_another_user_notifications(client: TestClient, sec_db: Session):
    """Candidate A cannot read or mark Candidate B's notifications."""
    cand_a = create_user(sec_db, "notif_user_a@example.com")
    cand_b = create_user(sec_db, "notif_user_b@example.com")

    notif_b = Notification(
        user_id=cand_b.id,
        notification_type=NotificationType.APPLICATION_STATUS_CHANGED.value,
        title="Secret Notification",
        message="Confidential interview details",
    )
    sec_db.add(notif_b)
    sec_db.commit()

    res = client.get(f"/api/v1/notifications/{notif_b.id}", headers=auth_headers(cand_a))
    assert res.status_code == 403


# ==============================================================================
# 3. NOTIFICATION & EMAIL SECURITY TESTS
# ==============================================================================

def test_notification_preference_isolation(client: TestClient, sec_db: Session):
    """Users only receive and mutate their own notification preferences."""
    cand_a = create_user(sec_db, "pref_user_a@example.com")
    cand_b = create_user(sec_db, "pref_user_b@example.com")

    # Update preferences for User A via PUT
    res_put = client.put(
        "/api/v1/notification-preferences",
        headers=auth_headers(cand_a),
        json={"email_application_updates": False, "in_app_system": False},
    )
    assert res_put.status_code == 200
    assert res_put.json()["email_application_updates"] is False

    # Verify User B's preferences remain default / unaffected
    res_b = client.get("/api/v1/notification-preferences", headers=auth_headers(cand_b))
    assert res_b.status_code == 200
    assert res_b.json()["email_application_updates"] is True


def test_notification_mark_as_read_ownership_enforced(client: TestClient, sec_db: Session):
    """Attempting to mark another user's notification as read returns 403."""
    cand_a = create_user(sec_db, "mark_a@example.com")
    cand_b = create_user(sec_db, "mark_b@example.com")

    notif_b = Notification(
        user_id=cand_b.id,
        notification_type=NotificationType.APPLICATION_STATUS_CHANGED.value,
        title="Alert",
        message="Message",
        is_read=False,
    )
    sec_db.add(notif_b)
    sec_db.commit()

    res = client.patch(f"/api/v1/notifications/{notif_b.id}/read", headers=auth_headers(cand_a))
    assert res.status_code == 403


def test_email_service_safe_delivery_does_not_log_secrets():
    """Verify email service dispatch does not store SMTP passwords or auth secrets."""
    email_service.clear_sent_emails()
    email_service.send_email(
        recipient_email="security_test@example.com",
        subject="Safe Dispatch",
        text_body="Content without secrets",
        event_type="TEST_EVENT",
    )
    records = email_service.get_sent_emails()
    assert len(records) > 0
    latest = records[-1]
    assert latest["recipient_email"] == "security_test@example.com"
    assert "password" not in latest
    assert "secret" not in latest


def test_email_failure_does_not_crash_application_dispatch():
    """Simulate invalid email address: service returns False safely without throwing exceptions."""
    result = email_service.send_email(
        recipient_email="invalid-email-address",
        subject="Fail Safe",
        text_body="Should not crash",
    )
    assert result is False


# ==============================================================================
# 4. FILE UPLOAD SECURITY TESTS
# ==============================================================================

def test_file_upload_path_traversal_filename_sanitized(client: TestClient, sec_db: Session):
    """Path traversal sequences in upload filename are stripped before persistence."""
    cand = create_user(sec_db, "traversal_user@example.com")
    file_bytes = make_fake_pdf()
    files = {"file": ("../../../../etc/passwd.pdf", file_bytes, "application/pdf")}

    res = client.post("/api/v1/resumes", headers=auth_headers(cand), files=files)
    assert res.status_code == 201
    data = res.json()
    assert ".." not in data["original_filename"]
    assert "/" not in data["original_filename"]
    assert "\\" not in data["original_filename"]


def test_file_upload_null_byte_filename_rejected(client: TestClient, sec_db: Session):
    """Filenames containing null byte poison sequences must be rejected with 422."""
    cand = create_user(sec_db, "nullbyte_user@example.com")
    file_bytes = make_fake_pdf()

    with pytest.raises(HTTPException) as exc:
        resume_service.validate_file("resume\x00.pdf", "application/pdf", file_bytes)
    assert exc.value.status_code == 422
    assert "null byte" in exc.value.detail.lower()


def test_file_upload_executable_extension_rejected(client: TestClient, sec_db: Session):
    """Executable extensions (.exe, .php, .sh) must be strictly rejected."""
    cand = create_user(sec_db, "exe_user@example.com")
    for bad_name in ["malware.exe", "script.php", "payload.pdf.exe", "attack.sh"]:
        files = {"file": (bad_name, b"echo hack", "application/octet-stream")}
        res = client.post("/api/v1/resumes", headers=auth_headers(cand), files=files)
        assert res.status_code == 422


def test_file_upload_corrupted_pdf_signature_rejected(client: TestClient, sec_db: Session):
    """Files named .pdf without valid %PDF- magic signature must be rejected."""
    cand = create_user(sec_db, "magic_pdf@example.com")
    files = {"file": ("fake.pdf", b"NOT_A_REAL_PDF_CONTENT", "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(cand), files=files)
    assert res.status_code == 422
    assert "signature" in res.json().get("detail", "").lower()


def test_file_upload_corrupted_docx_archive_rejected(client: TestClient, sec_db: Session):
    """Files named .docx that are not valid zip archives must be rejected."""
    cand = create_user(sec_db, "magic_docx@example.com")
    files = {"file": ("fake.docx", b"PK_NOT_A_VALID_ZIP_ARCHIVE", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    res = client.post("/api/v1/resumes", headers=auth_headers(cand), files=files)
    assert res.status_code == 422


def test_file_upload_oversized_file_rejected(client: TestClient, sec_db: Session):
    """Files exceeding 5 MB limit must be rejected with 413 Payload Too Large."""
    cand = create_user(sec_db, "oversized@example.com")
    oversized_data = b"%PDF-1.4\n" + (b"0" * (5 * 1024 * 1024 + 1024))
    files = {"file": ("huge.pdf", oversized_data, "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(cand), files=files)
    assert res.status_code == 413


# ==============================================================================
# 5. INPUT VALIDATION & SCHEMAS
# ==============================================================================

def test_validation_javascript_url_rejected_in_profile(client: TestClient, sec_db: Session):
    """Profile URL fields must reject javascript: URI schemes."""
    cand = create_user(sec_db, "xss_url_user@example.com")
    payload = {"website_url": "javascript:alert('XSS')"}
    res = client.post("/api/v1/profile", headers=auth_headers(cand), json=payload)
    assert res.status_code == 422
    assert "disallowed or insecure scheme" in res.text.lower()


def test_validation_negative_pagination_rejected(client: TestClient, sec_db: Session):
    """Negative page numbers must be rejected with 422."""
    cand = create_user(sec_db, "neg_page@example.com")
    res = client.get("/api/v1/jobs?page=-1&page_size=10", headers=auth_headers(cand))
    assert res.status_code == 422


def test_validation_excessive_page_size_rejected(client: TestClient, sec_db: Session):
    """Requesting unbounded page size (> 100) must be rejected with 422."""
    cand = create_user(sec_db, "huge_page@example.com")
    res = client.get("/api/v1/jobs?page=1&page_size=500", headers=auth_headers(cand))
    assert res.status_code == 422


def test_validation_invalid_enum_rejected(client: TestClient, sec_db: Session):
    """Invalid enum strings must be rejected with 422."""
    cand = create_user(sec_db, "bad_enum@example.com")
    res = client.get("/api/v1/applications/me?status=INVALID_STATUS_STRING", headers=auth_headers(cand))
    assert res.status_code == 422


def test_validation_oversized_string_rejected(client: TestClient, sec_db: Session):
    """Strings exceeding schema max length constraints must be rejected."""
    cand = create_user(sec_db, "long_str@example.com")
    payload = {"headline": "A" * 600}  # headline max_length is 255
    res = client.post("/api/v1/profile", headers=auth_headers(cand), json=payload)
    assert res.status_code == 422


def test_validation_invalid_id_type_rejected(client: TestClient, sec_db: Session):
    """Supplying non-integer strings for numeric path parameters returns 422."""
    cand = create_user(sec_db, "alpha_id@example.com")
    res = client.get("/api/v1/applications/not-a-number", headers=auth_headers(cand))
    assert res.status_code == 422


# ==============================================================================
# 6. SQL INJECTION & DATABASE SAFETY
# ==============================================================================

def test_sql_injection_search_query_characters_safe(client: TestClient, sec_db: Session):
    """Malicious SQL strings in search filters must execute safely without errors."""
    cand = create_user(sec_db, "sql_search@example.com")
    payloads = [
        "' OR '1'='1",
        "'; DROP TABLE users; --",
        "UNION SELECT null, null, null--",
        "1' OR '1' = '1' --",
    ]
    for q in payloads:
        res = client.get(f"/api/v1/jobs?q={q}", headers=auth_headers(cand))
        assert res.status_code == 200
        assert "items" in res.json()


def test_sql_injection_wildcard_abuse_safe(client: TestClient, sec_db: Session):
    """SQL wildcard abuse (repeated %, _) must not crash the service or freeze."""
    cand = create_user(sec_db, "wildcard_user@example.com")
    res = client.get("/api/v1/jobs?q=%%%%%%%%%%%%%%%%", headers=auth_headers(cand))
    assert res.status_code == 200


def test_sorting_whitelist_arbitrary_column_safe(client: TestClient, sec_db: Session):
    """Supplying malicious or non-existent sort_by fields is safely rejected by Enum validation."""
    cand = create_user(sec_db, "sort_sql@example.com")
    # API enum check rejects invalid sorting fields
    res = client.get("/api/v1/jobs?sort_by=password_hash;--", headers=auth_headers(cand))
    assert res.status_code == 422

    # Direct service-layer check safely falls back to default sorting without executing arbitrary SQL
    items, total = job_service.get_multi(sec_db, sort_by="malicious_column; DROP TABLE users;")
    assert isinstance(items, list)


# ==============================================================================
# 7. SECURITY HEADERS & CORS
# ==============================================================================

def test_security_headers_present_in_responses(client: TestClient):
    """Verify security headers are attached to responses."""
    res = client.get("/")
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert "strict-origin" in res.headers.get("referrer-policy", "")
    assert res.headers.get("x-xss-protection") == "1; mode=block"


def test_content_security_policy_header_enforced(client: TestClient):
    """Verify Content-Security-Policy header is included."""
    res = client.get("/")
    assert "content-security-policy" in res.headers
    csp = res.headers["content-security-policy"]
    assert "default-src 'self'" in csp


def test_cors_disallows_arbitrary_unconfigured_origins(client: TestClient):
    """Unapproved origins must not receive Access-Control-Allow-Origin."""
    res = client.get("/", headers={"Origin": "http://malicious-attacker-site.com"})
    assert res.headers.get("access-control-allow-origin") != "http://malicious-attacker-site.com"


# ==============================================================================
# 8. AI ENDPOINT SECURITY
# ==============================================================================

def test_ai_unauthorized_candidate_cannot_analyze_foreign_resume(client: TestClient, sec_db: Session):
    """Candidate A cannot invoke AI analysis on Candidate B's resume."""
    cand_a = create_user(sec_db, "ai_cand_a@example.com")
    cand_b = create_user(sec_db, "ai_cand_b@example.com")

    resume_b = Resume(
        user_id=cand_b.id,
        original_filename="cand_b.pdf",
        storage_path="test/storage/b.pdf",
        file_size=1024,
        mime_type="application/pdf",
        file_extension=".pdf",
    )
    sec_db.add(resume_b)
    sec_db.commit()

    res = client.post(f"/api/v1/ai/resumes/{resume_b.id}/analyze", headers=auth_headers(cand_a))
    assert res.status_code == 403


def test_ai_recruiter_forbidden_from_arbitrary_candidate_resume_analysis(client: TestClient, sec_db: Session):
    """Recruiters are forbidden from calling candidate AI career endpoints."""
    recruiter = create_user(sec_db, "ai_recruiter@company.com", role=UserRole.RECRUITER)
    res = client.post("/api/v1/ai/resumes/1/analyze", headers=auth_headers(recruiter))
    assert res.status_code == 403


def test_ai_bounded_input_length(client: TestClient, sec_db: Session):
    """Ensure AI text processing handles maximum bounded text without crashing."""
    from app.ai.text_processor import text_processor
    huge_text = "Python developer " * 10000
    cleaned = text_processor.clean_text(huge_text)
    assert len(cleaned) <= settings.AI_MAX_TEXT_LENGTH


# ==============================================================================
# 9. RATE LIMITING & ABUSE PROTECTION
# ==============================================================================

def test_rate_limiter_exceeding_limit_returns_429():
    """InProcessRateLimiter correctly throws HTTP 429 when threshold is reached."""
    limiter = InProcessRateLimiter(limit=3, window_seconds=60, name="test_limit")

    class FakeRequest:
        def __init__(self, ip: str):
            self.headers = {}
            self.client = type("Client", (), {"host": ip})()

    req = FakeRequest("192.168.1.100")

    # First 3 allowed
    limiter.check_rate_limit(req)
    limiter.check_rate_limit(req)
    limiter.check_rate_limit(req)

    # 4th request must raise 429
    with pytest.raises(Exception) as exc_info:
        limiter.check_rate_limit(req)
    assert exc_info.value.status_code == 429


def test_rate_limiter_includes_retry_after_header():
    """HTTP 429 exceptions raised by rate limiter include Retry-After header."""
    limiter = InProcessRateLimiter(limit=1, window_seconds=30, name="test_retry")

    class FakeRequest:
        def __init__(self):
            self.headers = {}
            self.client = type("Client", (), {"host": "10.0.0.1"})()

    req = FakeRequest()
    limiter.check_rate_limit(req)

    with pytest.raises(Exception) as exc:
        limiter.check_rate_limit(req)
    assert exc.value.headers.get("Retry-After") is not None


def test_rate_limiter_memory_cleanup_does_not_grow_unbounded():
    """Stale timestamps outside the sliding window are cleanly pruned from memory."""
    limiter = InProcessRateLimiter(limit=5, window_seconds=1, name="test_cleanup")

    class FakeRequest:
        def __init__(self):
            self.headers = {}
            self.client = type("Client", (), {"host": "10.0.0.2"})()

    req = FakeRequest()
    limiter.check_rate_limit(req)
    key = limiter._get_client_key(req)

    assert len(limiter._history[key]) == 1

    # Simulate passing of time beyond window and cleanup trigger
    future_time = time.time() + 35.0
    limiter._cleanup_stale_entries(future_time)

    assert key not in limiter._history


# ==============================================================================
# 10. GLOBAL SAFE ERROR HANDLING
# ==============================================================================

def test_unhandled_exception_returns_500_without_stack_trace(client: TestClient, sec_db: Session, monkeypatch):
    """Unhandled server errors must return a safe generic 500 without stack traces."""
    from app.services.user_service import user_service

    def crash(*args, **kwargs):
        raise RuntimeError("Internal crash with /var/secret/path.key details and secret db connection")

    monkeypatch.setattr(user_service, "get_by_id", crash)

    admin = create_user(sec_db, "admin_crash@example.com", role=UserRole.ADMIN)
    res = client.get(f"/api/v1/users/{admin.id}", headers=auth_headers(admin))
    assert res.status_code == 500
    assert "Internal crash" not in res.text
    assert "/var/secret" not in res.text
    assert "internal server error occurred" in res.json().get("detail", "").lower()


def test_nonexistent_resource_returns_clean_404(client: TestClient, sec_db: Session):
    """Missing resource lookups return clean 404 without internal server error or leak."""
    cand = create_user(sec_db, "user_404@example.com")
    res = client.get("/api/v1/jobs/999999", headers=auth_headers(cand))
    assert res.status_code == 404
    assert "not found" in res.json().get("detail", "").lower()
