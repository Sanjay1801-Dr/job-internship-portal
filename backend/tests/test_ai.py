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
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.resume import Resume
from app.models.user import User, UserRole
from app.models.profile import JobseekerProfile, JobseekerSkill, Skill, ProficiencyLevel
from app.services.storage_service import local_storage_service

from app.ai.text_processor import text_processor
from app.ai.skill_extractor import skill_extractor
from app.ai.resume_parser import resume_parser
from app.ai.resume_analyzer import resume_analyzer
from app.ai.job_matcher import job_matcher
from app.ai.recommender import recommender


@pytest.fixture(scope="function")
def ai_db():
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
def client(ai_db: Session):
    def override_get_db():
        try:
            yield ai_db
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


def make_valid_pdf_bytes(text: str = "Python Developer skilled in FastAPI, React, and PostgreSQL.") -> bytes:
    # Construct minimal valid PDF with text stream
    stream_content = f"({text}) Tj".encode("latin-1")
    length = len(stream_content) + 24
    pdf = f"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj
4 0 obj << /Length {length} >> stream
BT
/F1 12 Tf
72 712 Td
{stream_content.decode('latin-1')}
ET
endstream
endobj
5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000366 00000 n 
trailer << /Size 6 /Root 1 0 R >>
startxref
443
%%EOF
"""
    return pdf.encode("latin-1")


def make_valid_docx_bytes(paragraphs: list) -> bytes:
    import docx
    doc = docx.Document()
    for p in paragraphs:
        doc.add_paragraph(p)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ==============================================================================
# 1. RESUME PARSER TESTS
# ==============================================================================

def test_resume_parser_pdf_extraction():
    sample_text = "Senior Python Engineer with experience in FastAPI and Docker"
    pdf_bytes = make_valid_pdf_bytes(sample_text)
    extracted = resume_parser.extract_text_from_bytes(pdf_bytes, file_extension=".pdf")
    assert "Python" in extracted
    assert "FastAPI" in extracted


def test_resume_parser_docx_extraction():
    paragraphs = [
        "Backend Developer with 4 years experience",
        "Proficient in Go, Kubernetes, PostgreSQL, and Redis",
        "Bachelor of Science in Computer Science"
    ]
    docx_bytes = make_valid_docx_bytes(paragraphs)
    extracted = resume_parser.extract_text_from_bytes(docx_bytes, file_extension=".docx")
    assert "Backend Developer" in extracted
    assert "Kubernetes" in extracted
    assert "Computer Science" in extracted


def test_resume_parser_malformed_pdf():
    malformed_bytes = b"%PDF-1.4 [corrupted header and incomplete object"
    extracted = resume_parser.extract_text_from_bytes(malformed_bytes, file_extension=".pdf")
    assert isinstance(extracted, str)
    # Should not throw exception, returns empty or partial string


def test_resume_parser_malformed_docx():
    malformed_bytes = b"PK\x03\x04 not a valid docx zip file payload"
    extracted = resume_parser.extract_text_from_bytes(malformed_bytes, file_extension=".docx")
    assert isinstance(extracted, str)
    assert extracted == ""


def test_resume_parser_empty_content():
    extracted = resume_parser.extract_text_from_bytes(b"", file_extension=".pdf")
    assert extracted == ""


# ==============================================================================
# 2. SKILL EXTRACTION & NORMALIZATION TESTS
# ==============================================================================

def test_skill_extractor_known_skills():
    text = "We are seeking a candidate experienced in Python, FastAPI, React, PostgreSQL, Docker, and AWS."
    skills = skill_extractor.extract_skills(text)
    assert "Python" in skills
    assert "FastAPI" in skills
    assert "React" in skills
    assert "PostgreSQL" in skills
    assert "Docker" in skills
    assert "AWS" in skills


def test_skill_extractor_aliases_normalized():
    # 'js' -> JavaScript, 'postgres' -> PostgreSQL, 'k8s' -> Kubernetes, 'reactjs' -> React
    text = "Proficient with js, ts, postgres, mongo, k8s, reactjs, and node.js."
    skills = skill_extractor.extract_skills(text)
    assert "JavaScript" in skills
    assert "TypeScript" in skills
    assert "PostgreSQL" in skills
    assert "MongoDB" in skills
    assert "Kubernetes" in skills
    assert "React" in skills
    assert "Node.js" in skills


def test_skill_extractor_symbol_languages():
    text = "Experienced with C++, C#, and .NET development."
    skills = skill_extractor.extract_skills(text)
    assert "C++" in skills
    assert "C#" in skills
    assert "ASP.NET" in skills


def test_skill_extractor_deduplication():
    text = "Python, python, PYTHON, and Python programming language."
    skills = skill_extractor.extract_skills(text)
    assert skills.count("Python") == 1


def test_skill_extractor_unknown_text():
    text = "The quick brown fox jumps over the lazy dog in the meadow."
    skills = skill_extractor.extract_skills(text)
    assert skills == []


def test_skill_extractor_categorization():
    skills = ["Python", "FastAPI", "React", "PostgreSQL", "Docker", "Machine Learning"]
    categorized = skill_extractor.categorize_skills(skills)
    assert "Python" in categorized.get("Programming", [])
    assert "FastAPI" in categorized.get("Backend", [])
    assert "React" in categorized.get("Frontend", [])
    assert "PostgreSQL" in categorized.get("Database", [])
    assert "Docker" in categorized.get("Cloud/DevOps", [])
    assert "Machine Learning" in categorized.get("AI/ML", [])


# ==============================================================================
# 3. TEXT PROCESSOR & SIMILARITY TESTS
# ==============================================================================

def test_text_processor_clean_text():
    dirty = "Hello \x00\x01 World!\r\n\r\n\r\nLine    three."
    cleaned = text_processor.clean_text(dirty)
    assert "\x00" not in cleaned
    assert "Line three." in cleaned


def test_text_processor_cosine_similarity_identical():
    text = "Senior Python engineer building distributed systems with microservices."
    sim = text_processor.compute_cosine_similarity(text, text)
    assert sim == 1.0


def test_text_processor_cosine_similarity_unrelated():
    text_a = "Gardening tips for growing organic tomatoes and roses in summer."
    text_b = "Kubernetes cluster configuration with terraform on cloud infrastructure."
    sim = text_processor.compute_cosine_similarity(text_a, text_b)
    assert sim < 0.20


def test_text_processor_cosine_similarity_empty():
    assert text_processor.compute_cosine_similarity("", "Sample text") == 0.0
    assert text_processor.compute_cosine_similarity("Sample text", "") == 0.0


# ==============================================================================
# 4. RESUME ANALYZER TESTS
# ==============================================================================

def test_resume_analyzer_experience_level_inference():
    senior_text = "Senior Software Architect with 8+ years of experience in distributed systems."
    assert resume_analyzer.determine_experience_level(senior_text) in ("Senior", "Lead / Expert")

    junior_text = "Recent computer science graduate with 1 year experience as junior developer."
    assert resume_analyzer.determine_experience_level(junior_text) == "Junior"

    empty_text = ""
    assert resume_analyzer.determine_experience_level(empty_text) == "Unknown"


def test_resume_analyzer_education_keywords():
    text = "Completed Bachelor of Science in Computer Science and Master of Science."
    degrees = resume_analyzer.extract_education_keywords(text)
    assert "Bachelor's Degree" in degrees
    assert "Master's Degree" in degrees
    assert "Computer Science / IT" in degrees


def test_resume_analyzer_quality_score_range():
    full_resume = """
    John Doe
    Email: john.doe@example.com | Phone: 555-123-4567 | github.com/johndoe
    
    Summary:
    Experienced Software Engineer with 5+ years of experience building scalable backend APIs.
    
    Skills:
    Python, FastAPI, Django, PostgreSQL, Redis, Docker, Kubernetes, AWS, Git, CI/CD, React
    
    Experience:
    Senior Backend Developer - Tech Corp (2021 - Present)
    - Architected microservices handling 10M+ daily requests, improving throughput by 45%.
    - Built RESTful APIs using FastAPI and PostgreSQL with 99.99% uptime.
    
    Education:
    Bachelor of Science in Computer Science - State University
    """
    analysis = resume_analyzer.analyze_resume_text(full_resume)
    score = analysis["resume_quality_score"]
    assert 0 <= score <= 100
    assert score >= 75  # High quality comprehensive resume
    assert "skills" in analysis["quality_breakdown"]
    assert len(analysis["skills"]) >= 8


def test_resume_analyzer_strengths_and_improvements():
    sparse_resume = "I am a programmer. I know Python."
    analysis = resume_analyzer.analyze_resume_text(sparse_resume)
    assert len(analysis["improvement_areas"]) > 0
    # Suggestions should advise adding contact details, metrics, or education
    assert any("skills" in imp.lower() or "section" in imp.lower() or "metric" in imp.lower() for imp in analysis["improvement_areas"])


def test_resume_analyzer_empty_text():
    analysis = resume_analyzer.analyze_resume_text("")
    assert analysis["resume_quality_score"] == 0
    assert analysis["skills"] == []
    assert analysis["experience_level"] == "Unknown"


# ==============================================================================
# 5. JOB & INTERNSHIP MATCHER TESTS
# ==============================================================================

def test_job_matcher_deterministic_score():
    title = "Python Backend Developer"
    desc = "We need a Python developer experienced with FastAPI and PostgreSQL."
    cand_skills = ["Python", "FastAPI", "PostgreSQL", "Docker"]
    cand_text = "5 years experience in Python and FastAPI backend development."

    res1 = job_matcher.match(
        opportunity_title=title,
        opportunity_description=desc,
        opportunity_requirements="FastAPI, PostgreSQL",
        opportunity_skills=["Python", "FastAPI", "PostgreSQL"],
        opportunity_experience_level="Mid",
        candidate_skills=cand_skills,
        candidate_text=cand_text,
        candidate_experience_level="Intermediate",
        candidate_has_profile=True,
    )
    res2 = job_matcher.match(
        opportunity_title=title,
        opportunity_description=desc,
        opportunity_requirements="FastAPI, PostgreSQL",
        opportunity_skills=["Python", "FastAPI", "PostgreSQL"],
        opportunity_experience_level="Mid",
        candidate_skills=cand_skills,
        candidate_text=cand_text,
        candidate_experience_level="Intermediate",
        candidate_has_profile=True,
    )
    assert res1["match_score"] == res2["match_score"]
    assert res1["matched_skills"] == res2["matched_skills"]


def test_job_matcher_high_overlap():
    res = job_matcher.match(
        opportunity_title="Full Stack Developer",
        opportunity_description="React and Node.js developer building customer portals.",
        opportunity_requirements="React, Node.js, TypeScript",
        opportunity_skills=["React", "Node.js", "TypeScript"],
        opportunity_experience_level="Mid",
        candidate_skills=["React", "Node.js", "TypeScript", "HTML", "CSS"],
        candidate_text="Full Stack developer with strong React and Node.js expertise.",
        candidate_experience_level="Intermediate",
        candidate_has_profile=True,
    )
    assert res["match_score"] >= 75
    assert "React" in res["matched_skills"]
    assert "Node.js" in res["matched_skills"]
    assert len(res["missing_skills"]) == 0


def test_job_matcher_zero_overlap():
    res = job_matcher.match(
        opportunity_title="C++ Embedded Systems Engineer",
        opportunity_description="Firmware and real-time C++ microcontroller development.",
        opportunity_requirements="C++, RTOS, Assembly",
        opportunity_skills=["C++"],
        opportunity_experience_level="Senior",
        candidate_skills=["PHP", "WordPress"],
        candidate_text="WordPress website designer.",
        candidate_experience_level="Junior",
        candidate_has_profile=False,
    )
    assert res["match_score"] < 40
    assert "C++" in res["missing_skills"]
    assert len(res["matched_skills"]) == 0


def test_job_matcher_score_bounds():
    res = job_matcher.match(
        opportunity_title="DevOps Engineer",
        opportunity_description="Kubernetes, Terraform, AWS, Docker.",
        opportunity_requirements=None,
        opportunity_skills=["Docker", "Kubernetes", "AWS"],
        opportunity_experience_level="Mid",
        candidate_skills=[],
        candidate_text="",
        candidate_experience_level="Unknown",
        candidate_has_profile=False,
    )
    assert 0 <= res["match_score"] <= 100


def test_job_matcher_missing_and_matched_skills():
    req_skills = ["Python", "FastAPI", "Docker", "AWS", "Kubernetes"]
    cand_skills = ["Python", "FastAPI", "PostgreSQL"]

    res = job_matcher.match(
        opportunity_title="Cloud Engineer",
        opportunity_description="Build cloud backends.",
        opportunity_requirements=None,
        opportunity_skills=req_skills,
        opportunity_experience_level="Mid",
        candidate_skills=cand_skills,
        candidate_text="Python FastAPI backend developer.",
        candidate_experience_level="Mid",
    )
    assert set(res["matched_skills"]) == {"Python", "FastAPI"}
    assert set(res["missing_skills"]) == {"Docker", "AWS", "Kubernetes"}


# ==============================================================================
# 6. SKILL GAP ANALYSIS TESTS
# ==============================================================================

def test_skill_gap_analysis_partial_match():
    gap = job_matcher.analyze_skill_gap(
        opportunity_title="Backend Engineer",
        opportunity_description="FastAPI, PostgreSQL, Redis, and Celery.",
        opportunity_requirements="Docker, AWS",
        opportunity_skills=["Python", "FastAPI", "Docker", "AWS"],
        candidate_skills=["Python", "FastAPI"],
    )
    assert "Python" in gap["matched_skills"]
    assert "FastAPI" in gap["matched_skills"]
    assert "Docker" in gap["missing_skills"]
    assert "AWS" in gap["missing_skills"]
    assert len(gap["suggested_learning_areas"]) >= 2


def test_skill_gap_analysis_all_matched():
    gap = job_matcher.analyze_skill_gap(
        opportunity_title="Frontend Engineer",
        opportunity_description="React developer.",
        opportunity_requirements="React, Tailwind",
        opportunity_skills=["React", "Tailwind"],
        candidate_skills=["React", "Tailwind", "JavaScript"],
    )
    assert len(gap["missing_skills"]) == 0
    assert gap["match_percentage"] == 100
    assert any("possess all" in s.lower() for s in gap["suggested_learning_areas"])


def test_skill_gap_analysis_no_requirements():
    gap = job_matcher.analyze_skill_gap(
        opportunity_title="General Contributor",
        opportunity_description="General open position.",
        opportunity_requirements=None,
        opportunity_skills=None,
        candidate_skills=["Python"],
    )
    assert isinstance(gap["current_skills"], list)
    assert gap["missing_skills"] == []


# ==============================================================================
# 7. RECOMMENDER ENGINE TESTS
# ==============================================================================

class MockCompany:
    def __init__(self, name="TechCorp"):
        self.name = name


class MockPosting:
    def __init__(self, id, title, skills, description="Software Role", is_active=True, is_published=True):
        self.id = id
        self.title = title
        self.skills = skills
        self.description = description
        self.requirements = ", ".join(skills)
        self.experience_level = "Mid"
        self.company_id = 1
        self.company = MockCompany()
        self.location = "Remote"
        self.employment_type = "FULL_TIME"
        self.salary_min = 90000.0
        self.salary_max = 120000.0
        self.salary_currency = "USD"
        self.duration = "12 Weeks"
        self.stipend = "$30/hr"
        self.stipend_min = 30.0
        self.stipend_max = 35.0
        self.is_active = is_active
        self.is_published = is_published
        self.created_at = "2026-01-01"


def test_recommender_ranks_highest_match_first():
    cand_skills = ["Python", "FastAPI", "PostgreSQL"]
    cand_text = "Python FastAPI and PostgreSQL backend engineer."

    job_high = MockPosting(1, "Python FastAPI Specialist", ["Python", "FastAPI", "PostgreSQL"])
    job_medium = MockPosting(2, "Python Data Analyst", ["Python", "Pandas", "NumPy"])
    job_low = MockPosting(3, "Ruby on Rails Developer", ["Ruby", "Rails"])

    ranked = recommender.rank_jobs(
        candidate_skills=cand_skills,
        candidate_text=cand_text,
        candidate_experience_level="Intermediate",
        candidate_has_profile=True,
        jobs=[job_low, job_high, job_medium],
        limit=10,
    )

    assert len(ranked) == 3
    assert ranked[0]["job_id"] == 1  # Highest overlap
    assert ranked[0]["match_score"] >= ranked[1]["match_score"]
    assert ranked[1]["match_score"] >= ranked[2]["match_score"]


def test_recommender_excludes_inactive_and_unpublished():
    cand_skills = ["Python"]
    cand_text = "Python engineer"

    job_active = MockPosting(1, "Active Job", ["Python"], is_active=True, is_published=True)
    job_inactive = MockPosting(2, "Inactive Job", ["Python"], is_active=False, is_published=True)
    job_draft = MockPosting(3, "Draft Job", ["Python"], is_active=True, is_published=False)

    ranked = recommender.rank_jobs(
        candidate_skills=cand_skills,
        candidate_text=cand_text,
        candidate_experience_level="Mid",
        candidate_has_profile=True,
        jobs=[job_active, job_inactive, job_draft],
        limit=10,
    )

    assert len(ranked) == 1
    assert ranked[0]["job_id"] == 1


def test_recommender_respects_limit():
    cand_skills = ["Python"]
    cand_text = "Python developer"

    postings = [MockPosting(i, f"Job {i}", ["Python"]) for i in range(1, 15)]
    ranked = recommender.rank_jobs(
        candidate_skills=cand_skills,
        candidate_text=cand_text,
        candidate_experience_level="Mid",
        candidate_has_profile=True,
        jobs=postings,
        limit=5,
    )
    assert len(ranked) == 5


# ==============================================================================
# 8. API ENDPOINTS & AUTHORIZATION TESTS
# ==============================================================================

def test_ai_status_endpoint(client: TestClient):
    res = client.get("/api/v1/ai/status")
    assert res.status_code == 200
    data = res.json()
    assert data["ai_enabled"] is True
    assert "resume_parsing" in data["features"]


def test_ai_analyze_resume_authorized_owner(client: TestClient, ai_db: Session):
    candidate = make_user(ai_db, "owner@example.com")
    pdf_bytes = make_valid_pdf_bytes("Python and React developer with 3 years experience.")
    stored_name = local_storage_service.save_file(pdf_bytes, "owner_resume.pdf")

    resume = Resume(
        user_id=candidate.id,
        original_filename="owner_resume.pdf",
        stored_filename=stored_name,
        storage_path=stored_name,
        file_size=len(pdf_bytes),
        mime_type="application/pdf",
        file_extension=".pdf",
        is_default=True,
    )
    ai_db.add(resume)
    ai_db.commit()
    ai_db.refresh(resume)

    res = client.post(
        f"/api/v1/ai/resumes/{resume.id}/analyze",
        headers=auth_headers(candidate)
    )
    assert res.status_code == 200
    data = res.json()
    assert data["resume_id"] == resume.id
    assert "Python" in data["skills"]
    assert 0 <= data["resume_quality_score"] <= 100


def test_ai_analyze_resume_forbidden_for_other_candidate(client: TestClient, ai_db: Session):
    owner = make_user(ai_db, "candidate_a@example.com")
    intruder = make_user(ai_db, "candidate_b@example.com")

    pdf_bytes = make_valid_pdf_bytes("Python engineer.")
    stored_name = local_storage_service.save_file(pdf_bytes, "a_resume.pdf")

    resume = Resume(
        user_id=owner.id,
        original_filename="a_resume.pdf",
        stored_filename=stored_name,
        storage_path=stored_name,
        file_size=len(pdf_bytes),
        mime_type="application/pdf",
        file_extension=".pdf",
    )
    ai_db.add(resume)
    ai_db.commit()
    ai_db.refresh(resume)

    res = client.post(
        f"/api/v1/ai/resumes/{resume.id}/analyze",
        headers=auth_headers(intruder)
    )
    assert res.status_code == 403
    assert "not authorized" in res.json()["detail"].lower()


def test_ai_analyze_resume_forbidden_for_recruiter(client: TestClient, ai_db: Session):
    owner = make_user(ai_db, "cand_owner@example.com")
    recruiter = make_user(ai_db, "recruiter@example.com", role=UserRole.RECRUITER)

    pdf_bytes = make_valid_pdf_bytes("Python developer.")
    stored_name = local_storage_service.save_file(pdf_bytes, "cand_resume.pdf")

    resume = Resume(
        user_id=owner.id,
        original_filename="cand_resume.pdf",
        stored_filename=stored_name,
        storage_path=stored_name,
        file_size=len(pdf_bytes),
        mime_type="application/pdf",
        file_extension=".pdf",
    )
    ai_db.add(resume)
    ai_db.commit()
    ai_db.refresh(resume)

    res = client.post(
        f"/api/v1/ai/resumes/{resume.id}/analyze",
        headers=auth_headers(recruiter)
    )
    assert res.status_code == 403


def test_ai_analyze_resume_admin_allowed(client: TestClient, ai_db: Session):
    owner = make_user(ai_db, "cand_admin_test@example.com")
    admin = make_user(ai_db, "admin_ai@example.com", role=UserRole.ADMIN)

    pdf_bytes = make_valid_pdf_bytes("TypeScript and React developer.")
    stored_name = local_storage_service.save_file(pdf_bytes, "admin_test_resume.pdf")

    resume = Resume(
        user_id=owner.id,
        original_filename="admin_test_resume.pdf",
        stored_filename=stored_name,
        storage_path=stored_name,
        file_size=len(pdf_bytes),
        mime_type="application/pdf",
        file_extension=".pdf",
    )
    ai_db.add(resume)
    ai_db.commit()
    ai_db.refresh(resume)

    res = client.post(
        f"/api/v1/ai/resumes/{resume.id}/analyze",
        headers=auth_headers(admin)
    )
    assert res.status_code == 200
    assert "TypeScript" in res.json()["skills"]


def test_ai_match_job_endpoint(client: TestClient, ai_db: Session):
    candidate = make_user(ai_db, "match_cand@example.com")
    company = Company(name="Match Corp")
    ai_db.add(company)
    ai_db.commit()

    job = Job(
        company_id=company.id,
        title="Python Backend Engineer",
        description="Develop scalable FastAPI APIs with PostgreSQL and Redis.",
        location="Remote",
        skills=["Python", "FastAPI", "PostgreSQL"],
        is_active=True,
        is_published=True,
    )
    ai_db.add(job)
    ai_db.commit()

    # Add profile skill for candidate
    profile = JobseekerProfile(user_id=candidate.id, headline="Python Enthusiast")
    ai_db.add(profile)
    ai_db.commit()

    sk = Skill(name="Python")
    ai_db.add(sk)
    ai_db.commit()
    skill = JobseekerSkill(profile_id=profile.id, skill_id=sk.id, proficiency_level=ProficiencyLevel.ADVANCED)
    ai_db.add(skill)
    ai_db.commit()

    res = client.get(
        f"/api/v1/ai/match/jobs/{job.id}",
        headers=auth_headers(candidate)
    )
    assert res.status_code == 200
    data = res.json()
    assert data["target_id"] == job.id
    assert "Python" in data["matched_skills"]
    assert 0 <= data["match_score"] <= 100
    assert len(data["matching_reasons"]) > 0


def test_ai_skill_gap_job_endpoint(client: TestClient, ai_db: Session):
    candidate = make_user(ai_db, "gap_cand@example.com")
    company = Company(name="Gap Corp")
    ai_db.add(company)
    ai_db.commit()

    job = Job(
        company_id=company.id,
        title="Cloud Architect",
        description="Cloud engineering with AWS, Docker, and Kubernetes.",
        location="Remote",
        skills=["AWS", "Docker", "Kubernetes"],
        is_active=True,
        is_published=True,
    )
    ai_db.add(job)
    ai_db.commit()

    res = client.get(
        f"/api/v1/ai/skill-gap/jobs/{job.id}",
        headers=auth_headers(candidate)
    )
    assert res.status_code == 200
    data = res.json()
    assert data["target_id"] == job.id
    assert "AWS" in data["missing_skills"]
    assert len(data["suggested_learning_areas"]) > 0


def test_ai_job_recommendations_endpoint(client: TestClient, ai_db: Session):
    candidate = make_user(ai_db, "rec_cand@example.com")
    company = Company(name="Rec Corp")
    ai_db.add(company)
    ai_db.commit()

    job1 = Job(company_id=company.id, title="Python Dev", description="Python FastAPI", skills=["Python"], location="Remote", is_active=True, is_published=True)
    job2 = Job(company_id=company.id, title="Java Dev", description="Java Spring", skills=["Java"], location="Remote", is_active=True, is_published=True)
    ai_db.add_all([job1, job2])
    ai_db.commit()

    # Add profile skill
    profile = JobseekerProfile(user_id=candidate.id, headline="Python specialist")
    ai_db.add(profile)
    ai_db.commit()
    sk = Skill(name="Python")
    ai_db.add(sk)
    ai_db.commit()
    ai_db.add(JobseekerSkill(profile_id=profile.id, skill_id=sk.id, proficiency_level=ProficiencyLevel.ADVANCED))
    ai_db.commit()

    res = client.get(
        "/api/v1/ai/recommendations/jobs?limit=5",
        headers=auth_headers(candidate)
    )
    assert res.status_code == 200
    data = res.json()
    assert "items" in data
    assert len(data["items"]) >= 1
    # Python job should rank first
    assert data["items"][0]["title"] == "Python Dev"
