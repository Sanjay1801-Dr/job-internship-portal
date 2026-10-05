import io
import os
import zipfile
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
from app.models.company import Company
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User, UserRole
from app.services.storage_service import local_storage_service


@pytest.fixture(scope="function")
def resume_db():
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
def client(resume_db: Session):
    def override_get_db():
        try:
            yield resume_db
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


def make_fake_pdf(content: bytes = b"%PDF-1.4 Test Resume Content %%EOF") -> bytes:
    return content


def make_fake_docx(valid: bool = True) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        if valid:
            zf.writestr("[Content_Types].xml", "<Types></Types>")
            zf.writestr("word/document.xml", "<w:document></w:document>")
        else:
            zf.writestr("some_script.py", "print('malicious')")
    return buffer.getvalue()


# ==============================================================================
# 1. UPLOAD VALIDATION & SECURITY TESTS
# ==============================================================================

def test_jobseeker_upload_valid_pdf(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "pdf_candidate@example.com")
    pdf_bytes = make_fake_pdf()

    files = {"file": ("john_cv.pdf", pdf_bytes, "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 201
    data = res.json()
    assert data["original_filename"] == "john_cv.pdf"
    assert data["mime_type"] == "application/pdf"
    assert data["file_extension"] == ".pdf"
    assert data["is_default"] is True
    assert data["file_size"] == len(pdf_bytes)
    assert "download_url" in data


def test_jobseeker_upload_valid_docx(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "docx_candidate@example.com")
    docx_bytes = make_fake_docx(valid=True)

    files = {
        "file": (
            "alice_resume.docx",
            docx_bytes,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    }
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 201
    data = res.json()
    assert data["original_filename"] == "alice_resume.docx"
    assert data["file_extension"] == ".docx"
    assert data["mime_type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    assert data["is_default"] is True


def test_unauthenticated_upload_rejected(client: TestClient):
    pdf_bytes = make_fake_pdf()
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    res = client.post("/api/v1/resumes", files=files)
    assert res.status_code == 401


def test_recruiter_upload_rejected(client: TestClient, resume_db: Session):
    recruiter = make_user(resume_db, "recruiter@company.com", role=UserRole.RECRUITER)
    pdf_bytes = make_fake_pdf()
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(recruiter), files=files)
    assert res.status_code == 403


def test_admin_upload_rejected(client: TestClient, resume_db: Session):
    admin = make_user(resume_db, "admin@portal.com", role=UserRole.ADMIN)
    pdf_bytes = make_fake_pdf()
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(admin), files=files)
    assert res.status_code == 403


def test_invalid_extension_rejected(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "bad_ext@example.com")
    # Rejected extensions
    for ext, content_type in [
        ("script.exe", "application/octet-stream"),
        ("code.py", "text/x-python"),
        ("malicious.js", "application/javascript"),
        ("photo.png", "image/png"),
        ("doc.txt", "text/plain"),
    ]:
        files = {"file": (f"test.{ext}", b"some content", content_type)}
        res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
        assert res.status_code == 422


def test_invalid_mime_type_rejected(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "bad_mime@example.com")
    # PDF extension but HTML/executable mime type
    files = {"file": ("resume.pdf", make_fake_pdf(), "text/html")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 422


def test_invalid_pdf_signature_rejected(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "fake_pdf@example.com")
    fake_pdf = b"NOT_A_REAL_PDF_FILE_HEADER"
    files = {"file": ("resume.pdf", fake_pdf, "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 422
    assert "PDF" in res.json()["detail"]


def test_invalid_docx_rejected(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "fake_docx@example.com")
    # 1. Plain text with .docx extension
    files = {"file": ("resume.docx", b"Plain text not a zip", "application/octet-stream")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 422

    # 2. Valid zip but missing Word OpenXML document structure
    invalid_zip = make_fake_docx(valid=False)
    files2 = {"file": ("resume.docx", invalid_zip, "application/octet-stream")}
    res2 = client.post("/api/v1/resumes", headers=auth_headers(user), files=files2)
    assert res2.status_code == 422


def test_oversized_file_rejected(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "large_file@example.com")
    # 5.5 MB of fake PDF
    large_pdf = b"%PDF-1.4" + b"A" * (5500 * 1024)
    files = {"file": ("big_resume.pdf", large_pdf, "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 413


def test_path_traversal_filename_sanitized(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "path_traversal@example.com")
    files = {"file": ("../../../../etc/passwd.pdf", make_fake_pdf(), "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 201
    data = res.json()
    assert ".." not in data["original_filename"]
    assert "/" not in data["original_filename"]
    assert "\\" not in data["original_filename"]
    assert data["original_filename"] == "passwd.pdf"


def test_original_filename_as_metadata_and_safe_uuid_storage(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "safe_uuid@example.com")
    files = {"file": ("my special resume (2026).pdf", make_fake_pdf(), "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    assert res.status_code == 201

    resume_record = resume_db.query(Resume).filter(Resume.id == res.json()["id"]).first()
    assert resume_record is not None
    # Original filename kept
    assert resume_record.original_filename == "my special resume (2026).pdf"
    # Stored filename is randomized UUID
    assert resume_record.stored_filename != resume_record.original_filename
    assert resume_record.stored_filename.endswith(".pdf")
    assert len(resume_record.stored_filename) > 30


# ==============================================================================
# 2. OWNERSHIP & RBAC ISOLATION TESTS
# ==============================================================================

def test_jobseeker_sees_only_own_resumes(client: TestClient, resume_db: Session):
    user1 = make_user(resume_db, "user1@example.com")
    user2 = make_user(resume_db, "user2@example.com")

    # User 1 uploads 2 resumes
    client.post("/api/v1/resumes", headers=auth_headers(user1), files={"file": ("r1.pdf", make_fake_pdf(), "application/pdf")})
    client.post("/api/v1/resumes", headers=auth_headers(user1), files={"file": ("r2.pdf", make_fake_pdf(), "application/pdf")})

    # User 2 uploads 1 resume
    client.post("/api/v1/resumes", headers=auth_headers(user2), files={"file": ("r3.pdf", make_fake_pdf(), "application/pdf")})

    res1 = client.get("/api/v1/resumes/me", headers=auth_headers(user1))
    assert res1.status_code == 200
    assert len(res1.json()) == 2

    res2 = client.get("/api/v1/resumes/me", headers=auth_headers(user2))
    assert res2.status_code == 200
    assert len(res2.json()) == 1
    assert res2.json()[0]["original_filename"] == "r3.pdf"


def test_jobseeker_cannot_view_another_users_resume(client: TestClient, resume_db: Session):
    user1 = make_user(resume_db, "u1_view@example.com")
    user2 = make_user(resume_db, "u2_view@example.com")

    res = client.post("/api/v1/resumes", headers=auth_headers(user1), files={"file": ("u1.pdf", make_fake_pdf(), "application/pdf")})
    resume_id = res.json()["id"]

    # User 2 tries to view User 1's resume
    res2 = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers(user2))
    assert res2.status_code == 403


def test_jobseeker_cannot_download_another_users_resume(client: TestClient, resume_db: Session):
    user1 = make_user(resume_db, "u1_dl@example.com")
    user2 = make_user(resume_db, "u2_dl@example.com")

    res = client.post("/api/v1/resumes", headers=auth_headers(user1), files={"file": ("u1_dl.pdf", make_fake_pdf(), "application/pdf")})
    resume_id = res.json()["id"]

    # User 2 tries to download User 1's resume
    res2 = client.get(f"/api/v1/resumes/{resume_id}/download", headers=auth_headers(user2))
    assert res2.status_code == 403


def test_jobseeker_cannot_delete_another_users_resume(client: TestClient, resume_db: Session):
    user1 = make_user(resume_db, "u1_del@example.com")
    user2 = make_user(resume_db, "u2_del@example.com")

    res = client.post("/api/v1/resumes", headers=auth_headers(user1), files={"file": ("u1_del.pdf", make_fake_pdf(), "application/pdf")})
    resume_id = res.json()["id"]

    # User 2 tries to delete User 1's resume
    res2 = client.delete(f"/api/v1/resumes/{resume_id}", headers=auth_headers(user2))
    assert res2.status_code == 403


def test_jobseeker_cannot_set_another_users_resume_as_default(client: TestClient, resume_db: Session):
    user1 = make_user(resume_db, "u1_def@example.com")
    user2 = make_user(resume_db, "u2_def@example.com")

    res = client.post("/api/v1/resumes", headers=auth_headers(user1), files={"file": ("u1_def.pdf", make_fake_pdf(), "application/pdf")})
    resume_id = res.json()["id"]

    # User 2 tries to set User 1's resume as default
    res2 = client.patch(f"/api/v1/resumes/{resume_id}/default", headers=auth_headers(user2))
    assert res2.status_code == 403


# ==============================================================================
# 3. DEFAULT RESUME SWITCHING & UNIQUENESS TESTS
# ==============================================================================

def test_first_resume_is_default_and_switching_unsets_previous(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "switch_def@example.com")

    # 1. First upload -> automatically default
    r1 = client.post("/api/v1/resumes", headers=auth_headers(user), files={"file": ("cv1.pdf", make_fake_pdf(), "application/pdf")}).json()
    assert r1["is_default"] is True

    # 2. Second upload -> default is False
    r2 = client.post("/api/v1/resumes", headers=auth_headers(user), files={"file": ("cv2.pdf", make_fake_pdf(), "application/pdf")}).json()
    assert r2["is_default"] is False

    # 3. Switch default to resume 2
    switch_res = client.patch(f"/api/v1/resumes/{r2['id']}/default", headers=auth_headers(user))
    assert switch_res.status_code == 200
    assert switch_res.json()["is_default"] is True

    # 4. Verify resume 1 is no longer default
    r1_updated = client.get(f"/api/v1/resumes/{r1['id']}", headers=auth_headers(user)).json()
    assert r1_updated["is_default"] is False

    # 5. Verify exactly one default exists in DB
    defaults = resume_db.query(Resume).filter(Resume.user_id == user.id, Resume.is_default == True).all()
    assert len(defaults) == 1
    assert defaults[0].id == r2["id"]


# ==============================================================================
# 4. REPLACE, DELETE & STORAGE CLEANUP TESTS
# ==============================================================================

def test_replace_resume_validates_and_preserves_id(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "replace@example.com")
    pdf1 = make_fake_pdf(b"%PDF-1.4 Version 1 %%EOF")
    init_res = client.post("/api/v1/resumes", headers=auth_headers(user), files={"file": ("initial.pdf", pdf1, "application/pdf")})
    resume_id = init_res.json()["id"]

    # 1. Attempt replace with invalid file -> rejected, original untouched
    bad_replace = client.put(f"/api/v1/resumes/{resume_id}", headers=auth_headers(user), files={"file": ("bad.exe", b"not pdf", "application/octet-stream")})
    assert bad_replace.status_code == 422

    # 2. Replace with valid docx
    docx_bytes = make_fake_docx(valid=True)
    good_replace = client.put(
        f"/api/v1/resumes/{resume_id}",
        headers=auth_headers(user),
        files={"file": ("updated.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    )
    assert good_replace.status_code == 200
    data = good_replace.json()
    assert data["id"] == resume_id
    assert data["original_filename"] == "updated.docx"
    assert data["file_extension"] == ".docx"
    assert data["is_default"] is True


def test_delete_resume_removes_db_and_physical_file(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "delete_me@example.com")
    pdf = make_fake_pdf(b"%PDF-1.4 To be deleted %%EOF")
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files={"file": ("bye.pdf", pdf, "application/pdf")})
    resume_id = res.json()["id"]

    record = resume_db.query(Resume).filter(Resume.id == resume_id).first()
    storage_path = record.storage_path
    assert local_storage_service.file_exists(storage_path)

    # Delete
    del_res = client.delete(f"/api/v1/resumes/{resume_id}", headers=auth_headers(user))
    assert del_res.status_code == 200

    # Verify DB removed
    assert resume_db.query(Resume).filter(Resume.id == resume_id).first() is None
    # Verify file removed
    assert not local_storage_service.file_exists(storage_path)


# ==============================================================================
# 5. APPLICATION INTEGRATION & SET NULL SAFETY TESTS
# ==============================================================================

def test_candidate_apply_with_own_resume_and_foreign_rejection(client: TestClient, resume_db: Session):
    candidate1 = make_user(resume_db, "cand1@example.com")
    candidate2 = make_user(resume_db, "cand2@example.com")
    company = Company(name="Tech Corp", location="NYC", is_active=True)
    resume_db.add(company)
    resume_db.commit()

    job = Job(
        company_id=company.id,
        title="Software Engineer",
        description="Write code",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="ENTRY",
        is_active=True,
        is_published=True,
    )
    resume_db.add(job)
    resume_db.commit()

    # Candidate 1 uploads resume
    r1 = client.post("/api/v1/resumes", headers=auth_headers(candidate1), files={"file": ("cand1.pdf", make_fake_pdf(), "application/pdf")}).json()
    r1_id = r1["id"]

    # Candidate 2 tries to apply using Candidate 1's resume -> 400 Bad Request
    c2_bad = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        headers=auth_headers(candidate2),
        json={"cover_letter": "Hello", "resume_id": r1_id},
    )
    assert c2_bad.status_code == 400

    # Candidate 1 applies with own resume -> 201 Created
    c1_good = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        headers=auth_headers(candidate1),
        json={"cover_letter": "I am great", "resume_id": r1_id},
    )
    assert c1_good.status_code == 201
    app_data = c1_good.json()
    assert app_data["resume_id"] == r1_id
    assert app_data["resume"]["original_filename"] == "cand1.pdf"


def test_resume_deletion_does_not_delete_application(client: TestClient, resume_db: Session):
    candidate = make_user(resume_db, "cand_del_app@example.com")
    company = Company(name="Acme Inc", location="SF", is_active=True)
    resume_db.add(company)
    resume_db.commit()

    job = Job(
        company_id=company.id,
        title="DevOps Engineer",
        description="Manage cloud",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="SENIOR",
        is_active=True,
        is_published=True,
    )
    resume_db.add(job)
    resume_db.commit()

    r = client.post("/api/v1/resumes", headers=auth_headers(candidate), files={"file": ("devops.pdf", make_fake_pdf(), "application/pdf")}).json()
    r_id = r["id"]

    app_res = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        headers=auth_headers(candidate),
        json={"cover_letter": "Devops expert", "resume_id": r_id},
    )
    assert app_res.status_code == 201
    application_id = app_res.json()["id"]

    # Candidate deletes resume
    del_res = client.delete(f"/api/v1/resumes/{r_id}", headers=auth_headers(candidate))
    assert del_res.status_code == 200

    # Application MUST STILL EXIST!
    app_after = client.get(f"/api/v1/applications/{application_id}", headers=auth_headers(candidate))
    assert app_after.status_code == 200
    assert app_after.json()["resume_id"] is None
    assert app_after.json()["resume"] is None


# ==============================================================================
# 6. RECRUITER APPLICATION-SCOPED ACCESS TESTS
# ==============================================================================

def test_recruiter_resume_access_control(client: TestClient, resume_db: Session):
    companyA = Company(name="Company A", location="Boston", is_active=True)
    companyB = Company(name="Company B", location="Seattle", is_active=True)
    resume_db.add_all([companyA, companyB])
    resume_db.commit()

    recruiterA = make_user(resume_db, "recA@compA.com", role=UserRole.RECRUITER, company_id=companyA.id)
    recruiterB = make_user(resume_db, "recB@compB.com", role=UserRole.RECRUITER, company_id=companyB.id)
    candidate = make_user(resume_db, "cand_comp@example.com")

    jobA = Job(
        company_id=companyA.id,
        title="Frontend Dev",
        description="React",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="ENTRY",
        is_active=True,
        is_published=True,
    )
    resume_db.add(jobA)
    resume_db.commit()

    # Candidate uploads resume and applies to Company A's job
    r = client.post("/api/v1/resumes", headers=auth_headers(candidate), files={"file": ("react_cv.pdf", make_fake_pdf(), "application/pdf")}).json()
    r_id = r["id"]

    app_res = client.post(
        f"/api/v1/applications/jobs/{jobA.id}",
        headers=auth_headers(candidate),
        json={"resume_id": r_id},
    )
    app_id = app_res.json()["id"]

    # 1. Recruiter A CANNOT download via candidate private endpoint /api/v1/resumes/{r_id}/download
    res_direct = client.get(f"/api/v1/resumes/{r_id}/download", headers=auth_headers(recruiterA))
    assert res_direct.status_code == 403

    # 2. Recruiter A CAN download via application-scoped endpoint /api/v1/applications/{app_id}/resume
    res_app_dl = client.get(f"/api/v1/applications/{app_id}/resume", headers=auth_headers(recruiterA))
    assert res_app_dl.status_code == 200
    assert res_app_dl.headers["content-type"] == "application/pdf"
    assert "attachment" in res_app_dl.headers.get("content-disposition", "")
    assert "react_cv.pdf" in res_app_dl.headers.get("content-disposition", "")

    # 3. Recruiter B from another company CANNOT download from Company A's application
    res_compB_dl = client.get(f"/api/v1/applications/{app_id}/resume", headers=auth_headers(recruiterB))
    assert res_compB_dl.status_code == 403


def test_download_response_headers_and_filename(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "headers_test@example.com")
    files = {"file": ("my_resume_v1.pdf", make_fake_pdf(), "application/pdf")}
    res = client.post("/api/v1/resumes", headers=auth_headers(user), files=files)
    r_id = res.json()["id"]

    dl = client.get(f"/api/v1/resumes/{r_id}/download", headers=auth_headers(user))
    assert dl.status_code == 200
    assert dl.headers["content-type"] == "application/pdf"
    assert 'attachment; filename="my_resume_v1.pdf"' in dl.headers["content-disposition"]
    assert "no-cache" in dl.headers.get("cache-control", "")


def test_apply_without_resume_still_works(client: TestClient, resume_db: Session):
    candidate = make_user(resume_db, "no_resume_cand@example.com")
    company = Company(name="General Inc", location="Austin", is_active=True)
    resume_db.add(company)
    resume_db.commit()

    job = Job(
        company_id=company.id,
        title="QA Tester",
        description="Test software",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="ENTRY",
        is_active=True,
        is_published=True,
    )
    resume_db.add(job)
    resume_db.commit()

    res = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        headers=auth_headers(candidate),
        json={"cover_letter": "I have skills without a PDF.", "resume_id": None},
    )
    assert res.status_code == 201
    assert res.json()["resume_id"] is None


def test_missing_resume_returns_404(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "missing_test@example.com")
    res = client.get("/api/v1/resumes/99999", headers=auth_headers(user))
    assert res.status_code == 404


def test_delete_nonexistent_resume_returns_404(client: TestClient, resume_db: Session):
    user = make_user(resume_db, "del_missing@example.com")
    res = client.delete("/api/v1/resumes/99999", headers=auth_headers(user))
    assert res.status_code == 404


def test_recruiter_application_without_resume_returns_404(client: TestClient, resume_db: Session):
    company = Company(name="NoResume Corp", location="Denver", is_active=True)
    resume_db.add(company)
    resume_db.commit()

    recruiter = make_user(resume_db, "rec_no_res@example.com", role=UserRole.RECRUITER, company_id=company.id)
    candidate = make_user(resume_db, "cand_no_res@example.com")

    job = Job(
        company_id=company.id,
        title="Support Specialist",
        description="Help users",
        location="Remote",
        employment_type="FULL_TIME",
        experience_level="ENTRY",
        is_active=True,
        is_published=True,
    )
    resume_db.add(job)
    resume_db.commit()

    app_res = client.post(
        f"/api/v1/applications/jobs/{job.id}",
        headers=auth_headers(candidate),
        json={"resume_id": None},
    )
    app_id = app_res.json()["id"]

    res = client.get(f"/api/v1/applications/{app_id}/resume", headers=auth_headers(recruiter))
    assert res.status_code == 404
    assert "No resume was attached" in res.json()["detail"]
