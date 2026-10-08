"""
seed_demo.py - Optional Demo & Presentation Data Generator
==============================================================================
FOR DEVELOPMENT AND DEMO ENVIRONMENTS ONLY.
NEVER RUN IN PRODUCTION WITH SENSITIVE/REAL DATA.

Creates safe, clearly synthetic demonstration records:
- 1 Demo Administrator: demo.admin@careerpulse.local
- 1 Demo Recruiter: demo.recruiter@careerpulse.local
- 1 Demo Candidate: demo.candidate@careerpulse.local
- 1 Demo Company: PulseTech Global
- 3 Demo Jobs (Senior Full-Stack Engineer, AI/NLP Engineer, Frontend Architect)
- 2 Demo Internships (Software Engineering Intern, Data Science Intern)
- 1 Demo Application (Candidate -> Senior Full-Stack Engineer)
- Default Notification Preferences and Welcome Notifications

Credentials (Development Only):
- Admin:     demo.admin@careerpulse.local     / AdminDemo123!
- Recruiter: demo.recruiter@careerpulse.local / RecruiterDemo123!
- Candidate: demo.candidate@careerpulse.local / CandidateDemo123!
==============================================================================
"""

import sys
import os
import argparse
from datetime import datetime, timezone, timedelta

# Ensure backend root is in Python module search path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_ROOT = os.path.dirname(CURRENT_DIR)
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from app.core.config import settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.user import User, UserRole
from app.models.company import Company, CompanySize
from app.models.job import Job
from app.models.internship import Internship
from app.models.profile import JobseekerProfile
from app.models.application import Application, ApplicationStatus
from app.models.notification import Notification, NotificationType
from app.models.notification_preference import NotificationPreference


def seed_demo_data(force: bool = False):
    print("=" * 70)
    print(" CareerPulse Portal - Safe Demo Data Seeding Script")
    print("=" * 70)

    # Safety guard: Prevent accidental execution in production
    if settings.ENVIRONMENT.lower() in ("production", "prod") and not force:
        print("[ABORT] Cannot run demo seeding in PRODUCTION environment without --force flag.")
        print("This safeguard prevents polluting live databases with synthetic accounts.")
        sys.exit(1)

    db = SessionLocal()
    try:
        print(f"Connecting to database via configured session...")

        # ------------------------------------------------------------------
        # 1. Demo Company
        # ------------------------------------------------------------------
        company = db.query(Company).filter(Company.name == "PulseTech Global").first()
        if not company:
            company = Company(
                name="PulseTech Global",
                legal_name="PulseTech Global Technologies Inc.",
                description=(
                    "PulseTech Global is a cloud-native software and AI engineering powerhouse "
                    "building high-scale digital platforms for modern enterprises."
                ),
                industry="Software & Internet",
                company_size=CompanySize.MEDIUM.value,
                founded_year=2021,
                website="https://pulsetech-global.example.com",
                email="contact@pulsetech.example.com",
                location="San Francisco, CA, USA",
                city="San Francisco",
                state="CA",
                country="USA",
                is_verified=True,
            )
            db.add(company)
            db.flush()
            print(f"[CREATED] Company: {company.name} (ID: {company.id})")
        else:
            print(f"[EXISTS] Company: {company.name} (ID: {company.id})")

        # ------------------------------------------------------------------
        # 2. Demo Users
        # ------------------------------------------------------------------
        # Demo Admin
        admin_email = "demo.admin@careerpulse.local"
        admin = db.query(User).filter(User.email == admin_email).first()
        if not admin:
            admin = User(
                full_name="Platform Administrator",
                email=admin_email,
                password_hash=hash_password("AdminDemo123!"),
                role=UserRole.ADMIN,
                is_active=True,
                is_verified=True,
            )
            db.add(admin)
            db.flush()
            print(f"[CREATED] Admin: {admin.email} (Password: AdminDemo123!)")
        else:
            print(f"[EXISTS] Admin: {admin.email}")

        # Demo Recruiter
        recruiter_email = "demo.recruiter@careerpulse.local"
        recruiter = db.query(User).filter(User.email == recruiter_email).first()
        if not recruiter:
            recruiter = User(
                full_name="Sarah Jenkins",
                email=recruiter_email,
                password_hash=hash_password("RecruiterDemo123!"),
                role=UserRole.RECRUITER,
                company_id=company.id,
                is_active=True,
                is_verified=True,
            )
            db.add(recruiter)
            db.flush()
            print(f"[CREATED] Recruiter: {recruiter.email} (Password: RecruiterDemo123!)")
        else:
            print(f"[EXISTS] Recruiter: {recruiter.email}")

        # Demo Candidate
        candidate_email = "demo.candidate@careerpulse.local"
        candidate = db.query(User).filter(User.email == candidate_email).first()
        if not candidate:
            candidate = User(
                full_name="Alex Rivera",
                email=candidate_email,
                password_hash=hash_password("CandidateDemo123!"),
                role=UserRole.JOB_SEEKER,
                is_active=True,
                is_verified=True,
            )
            db.add(candidate)
            db.flush()
            print(f"[CREATED] Candidate: {candidate.email} (Password: CandidateDemo123!)")
        else:
            print(f"[EXISTS] Candidate: {candidate.email}")

        # ------------------------------------------------------------------
        # 3. Demo Candidate Profile
        # ------------------------------------------------------------------
        profile = db.query(JobseekerProfile).filter(JobseekerProfile.user_id == candidate.id).first()
        if not profile:
            profile = JobseekerProfile(
                user_id=candidate.id,
                headline="Senior Full-Stack Engineer & Systems Builder",
                summary=(
                    "Full-Stack developer with 4+ years of hands-on experience designing robust "
                    "RESTful architectures using FastAPI and interactive SPAs with React. "
                    "Proficient in PostgreSQL, Docker, NLP fundamentals, and cloud deployments."
                ),
                phone="+1 (555) 019-2834",
                location="Austin, TX, USA",
                skills=["Python", "FastAPI", "React", "JavaScript", "PostgreSQL", "Docker", "SQL", "Tailwind CSS"],
            )
            db.add(profile)
            db.flush()
            print(f"[CREATED] Candidate Profile for: {candidate.full_name}")
        else:
            print(f"[EXISTS] Candidate Profile for: {candidate.full_name}")

        # ------------------------------------------------------------------
        # 4. Demo Notification Preferences
        # ------------------------------------------------------------------
        for usr in [admin, recruiter, candidate]:
            pref = db.query(NotificationPreference).filter(NotificationPreference.user_id == usr.id).first()
            if not pref:
                pref = NotificationPreference(
                    user_id=usr.id,
                    email_notifications=True,
                    in_app_notifications=True,
                    notify_application_status=True,
                    notify_new_application=True,
                    notify_job_alerts=True,
                    notify_marketing=False,
                )
                db.add(pref)
        db.flush()

        # ------------------------------------------------------------------
        # 5. Demo Job Postings
        # ------------------------------------------------------------------
        demo_jobs_data = [
            {
                "title": "Senior Full-Stack Engineer",
                "description": (
                    "We are seeking an experienced Full-Stack Engineer to lead development of our "
                    "core distributed talent platform. You will build high-concurrency APIs in FastAPI, "
                    "scaffold reactive UI components with React and Tailwind CSS, and maintain database "
                    "performance across PostgreSQL read replicas."
                ),
                "location": "Remote / San Francisco, CA",
                "employment_type": "FULL_TIME",
                "experience_level": "SENIOR",
                "salary_min": 135000.0,
                "salary_max": 165000.0,
                "salary_currency": "USD",
                "skills": ["Python", "FastAPI", "React", "PostgreSQL", "Docker", "REST API"],
                "requirements": "4+ years software development experience with Python and modern JS/TS frameworks.",
                "is_active": True,
            },
            {
                "title": "AI & NLP Machine Learning Engineer",
                "description": (
                    "Join our Applied AI team to expand our intelligent semantic resume parsing, "
                    "candidate ranking, and skill-gap recommendation systems. You will optimize TF-IDF, "
                    "cosine similarity algorithms, and feature vector caching pipelines."
                ),
                "location": "San Francisco, CA / Hybrid",
                "employment_type": "FULL_TIME",
                "experience_level": "MID",
                "salary_min": 140000.0,
                "salary_max": 175000.0,
                "salary_currency": "USD",
                "skills": ["Python", "scikit-learn", "TF-IDF", "NLP", "Machine Learning", "FastAPI"],
                "requirements": "Hands-on experience with Python ML toolkits (scikit-learn, NumPy) and NLP pipelines.",
                "is_active": True,
            },
            {
                "title": "Frontend Architect (React & Design Systems)",
                "description": (
                    "Lead the design and development of our next-generation applicant and recruiter "
                    "dashboards. You will ensure sub-second rendering, strict accessibility compliance, "
                    "and clean component composition."
                ),
                "location": "Remote",
                "employment_type": "FULL_TIME",
                "experience_level": "SENIOR",
                "salary_min": 130000.0,
                "salary_max": 160000.0,
                "salary_currency": "USD",
                "skills": ["React", "JavaScript", "Tailwind CSS", "Vite", "Responsive Design", "Accessibility"],
                "requirements": "Strong portfolio exhibiting clean React architecture and design systems.",
                "is_active": True,
            },
        ]

        created_jobs = []
        for job_data in demo_jobs_data:
            existing_job = db.query(Job).filter(
                Job.company_id == company.id,
                Job.title == job_data["title"]
            ).first()
            if not existing_job:
                new_job = Job(
                    company_id=company.id,
                    **job_data
                )
                db.add(new_job)
                db.flush()
                created_jobs.append(new_job)
                print(f"[CREATED] Job: {new_job.title} (ID: {new_job.id})")
            else:
                created_jobs.append(existing_job)
                print(f"[EXISTS] Job: {existing_job.title} (ID: {existing_job.id})")

        # ------------------------------------------------------------------
        # 6. Demo Internship Postings
        # ------------------------------------------------------------------
        demo_internships_data = [
            {
                "title": "Software Engineering Intern - Summer Cohort",
                "description": (
                    "A 12-week intensive internship working alongside senior staff engineers. "
                    "Contribute production code to microservices, automate unit testing, and participate "
                    "in architecture review sessions."
                ),
                "location": "Austin, TX / Hybrid",
                "duration": "12 Weeks",
                "stipend": "$45 / hour",
                "stipend_min": 45.0,
                "stipend_max": 45.0,
                "stipend_currency": "USD",
                "skills": ["Python", "JavaScript", "Git", "SQL"],
                "requirements": "Currently enrolled in Computer Science or related degree program graduating 2026/2027.",
                "responsibilities": "Ship features, write comprehensive unit tests, document APIs.",
                "internship_type": "FULL_TIME",
                "is_active": True,
                "application_deadline": datetime.now(timezone.utc) + timedelta(days=90),
            },
            {
                "title": "Data Science & Analytics Intern",
                "description": (
                    "Analyze platform matching telemetry, build automated executive dashboards, and "
                    "refine algorithmic candidate relevancy scoring models."
                ),
                "location": "Remote",
                "duration": "16 Weeks",
                "stipend": "$40 / hour",
                "stipend_min": 40.0,
                "stipend_max": 40.0,
                "stipend_currency": "USD",
                "skills": ["Python", "Pandas", "SQL", "Data Visualization"],
                "requirements": "Strong foundation in statistics, SQL queries, and Python data science stack.",
                "responsibilities": "Perform exploratory data analysis and build automated report pipelines.",
                "internship_type": "PART_TIME",
                "is_active": True,
                "application_deadline": datetime.now(timezone.utc) + timedelta(days=60),
            },
        ]

        for intern_data in demo_internships_data:
            existing_intern = db.query(Internship).filter(
                Internship.company_id == company.id,
                Internship.title == intern_data["title"]
            ).first()
            if not existing_intern:
                new_intern = Internship(
                    company_id=company.id,
                    **intern_data
                )
                db.add(new_intern)
                db.flush()
                print(f"[CREATED] Internship: {new_intern.title} (ID: {new_intern.id})")
            else:
                print(f"[EXISTS] Internship: {existing_intern.title} (ID: {existing_intern.id})")

        # ------------------------------------------------------------------
        # 7. Demo Application (Candidate -> Job 1)
        # ------------------------------------------------------------------
        if created_jobs:
            target_job = created_jobs[0]
            existing_app = db.query(Application).filter(
                Application.applicant_id == candidate.id,
                Application.job_id == target_job.id,
            ).first()

            if not existing_app:
                app_record = Application(
                    applicant_id=candidate.id,
                    job_id=target_job.id,
                    status=ApplicationStatus.UNDER_REVIEW,
                    cover_letter=(
                        "Dear Hiring Team at PulseTech Global,\n\n"
                        "I am thrilled to submit my application for the Senior Full-Stack Engineer opening. "
                        "Having built high-concurrency Python/FastAPI services coupled with React SPAs, "
                        "I am confident in my ability to make an immediate positive impact."
                    ),
                )
                db.add(app_record)
                db.flush()
                print(f"[CREATED] Application: Candidate -> '{target_job.title}' (Status: UNDER_REVIEW)")

                # Create welcome notification for candidate
                notif = Notification(
                    user_id=candidate.id,
                    notification_type=NotificationType.APPLICATION_STATUS,
                    title="Application Received",
                    message=f"Your application for '{target_job.title}' at {company.name} is now Under Review.",
                    reference_type="application",
                    reference_id=str(app_record.id),
                    is_read=False,
                )
                db.add(notif)
            else:
                print(f"[EXISTS] Application: Candidate -> '{target_job.title}'")

        db.commit()
        print("=" * 70)
        print(" Demo Data Seeding Completed Successfully!")
        print("=" * 70)
        print("Ready for local walkthroughs and presentation demos.")

    except Exception as exc:
        db.rollback()
        print(f"[ERROR] Seeding could not complete: {exc}")
        print("Tip: Verify your PostgreSQL database is running and reachable at the configured DATABASE_URL.")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed demo data for CareerPulse Job Portal")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force execution even if ENVIRONMENT is set to production"
    )
    args = parser.parse_args()
    seed_demo_data(force=args.force)
