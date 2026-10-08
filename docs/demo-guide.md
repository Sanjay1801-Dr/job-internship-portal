# CareerPulse Portfolio & Live Demo Guide

This document provides a structured, 5–10 minute demonstration walkthrough script for showcasing the **Full-Stack Job & Internship Portal (CareerPulse)** to recruiters, interviewers, and stakeholders.

---

## Pre-Demo Preparation (1 Minute)

1. Ensure the backend server is running:
   ```powershell
   cd backend
   .venv\Scripts\activate
   uvicorn app.main:app --port 8000
   ```
2. Ensure the frontend development server is running:
   ```powershell
   cd frontend
   npm run dev
   ```
3. *(Optional)* Seed synthetic demo data using the development script:
   ```powershell
   cd backend
   python scripts\seed_demo.py
   ```
   **Demo Accounts Available**:
   - **Candidate**: `demo.candidate@careerpulse.local` / `CandidateDemo123!`
   - **Recruiter**: `demo.recruiter@careerpulse.local` / `RecruiterDemo123!`
   - **Admin**: `demo.admin@careerpulse.local` / `AdminDemo123!`

---

## 5–10 Minute Walkthrough Script

### Act 1: The Landing Page & System Health (1 Minute)
- **Where to navigate**: `http://localhost:5173/`
- **What to show**:
  - Point out the modern, responsive hero section with quick category chips and search triggers.
  - Highlight the **Live Backend API Connection Card** demonstrating real-time health connectivity with the FastAPI server.
  - Scroll down to the features showcase highlighting the three user roles (Jobseeker, Recruiter, Admin) and the explainable AI intelligence engine.
- **Talking Point**:
  > *"CareerPulse is a full-stack, enterprise-grade talent platform built with React 19, FastAPI, and PostgreSQL. It features full role-based access control, cryptographic security with Argon2id, and local explainable NLP for resume matching."*

---

### Act 2: Candidate Journey — Profile, Resumes & AI Matching (3 Minutes)
- **Where to navigate**: Log in as `demo.candidate@careerpulse.local` (or register a new user).
- **Step 1: Profile Management (`/profile`)**:
  - Show the candidate profile dashboard.
  - Point out the profile completion metric, structured work experience timeline, education history, and interactive skill chips.
- **Step 2: Resume Management (`/resumes`)**:
  - Navigate to the Resume Manager.
  - Upload a sample PDF resume or inspect an existing one.
  - Highlight that file uploads are strictly validated using magic byte detection and capped at 5MB, with private server-side storage.
- **Step 3: AI Resume Intelligence (`/ai`)**:
  - Demonstrate the **AI Resume Analysis** tab: show extracted technical skills, resume quality score, and actionable improvement feedback.
  - Demonstrate **AI Job Matching**: compare the resume text directly against a job opening. Show the TF-IDF cosine similarity percentage score.
  - Demonstrate **Skill-Gap Analysis**: highlight the side-by-side view of matching skills vs. missing critical competencies.
- **Talking Point**:
  > *"Unlike black-box LLM APIs that introduce latency and API billing costs, CareerPulse uses a deterministic Python NLP pipeline powered by scikit-learn and TF-IDF vectorization. It provides instant, reproducible, and explainable match scores."*

---

### Act 3: Finding & Applying for Opportunities (2 Minutes)
- **Where to navigate**: `/jobs` and `/internships`
- **Step 1: Search & Multi-Facet Filtering**:
  - Filter jobs by keyword (e.g. `Engineer`), employment type (`Full-time`), or location (`Remote`).
  - Switch to the `/internships` tab to show dedicated student cohorts with stipend filters and application deadlines.
- **Step 2: Submitting an Application**:
  - Open a job posting (e.g. *Senior Full-Stack Engineer*).
  - Click **Apply Now**, attach the uploaded resume, add a personalized cover letter, and submit.
- **Step 3: Candidate Application Tracking (`/applications`)**:
  - Open the candidate's application tracker.
  - Show the real-time application status badge (`Under Review`, `Interviewing`, etc.) and historical activity timeline.

---

### Act 4: Recruiter Experience — Talent Pipeline & Evaluation (2 Minutes)
- **Where to navigate**: Log out and log in as `demo.recruiter@careerpulse.local`.
- **Step 1: Company Profile (`/recruiter/company`)**:
  - Show employer company details, branding, and verification status for *PulseTech Global*.
- **Step 2: Postings Management (`/recruiter/jobs`)**:
  - Show the job creation modal with salary range, required skills tagging, and active status toggles.
- **Step 3: Applicant Review Pipeline (`/recruiter/applications`)**:
  - Review applications received for company postings.
  - View candidate details and download their resume via the secure, authenticated file streaming endpoint.
  - Change the application status to `Interviewing` and add an internal recruiter evaluation note.
- **Talking Point**:
  > *"Recruiters have a comprehensive dashboard to manage openings and advance candidate stages. State transitions trigger automated in-app notifications and transactional emails."*

---

### Act 5: Real-Time Notifications & Preferences (1 Minute)
- **Where to navigate**: Click the notification bell in the navbar or go to `/notifications`.
- **What to show**:
  - Show the unread notification badge counter.
  - Display the in-app notification feed highlighting the status change generated in Act 4.
  - Click into `/settings/notifications` to showcase user preferences (toggles for email delivery, status updates, and new applicant alerts).

---

### Act 6: Administrative Governance & Audit (1 Minute)
- **Where to navigate**: Log out and log in as `demo.admin@careerpulse.local`.
- **Step 1: Platform Overview (`/admin`)**:
  - Show aggregate platform statistics: Total Users, Active Postings, Completed Applications, and System Verification metrics.
- **Step 2: Governance Controls**:
  - `/admin/users`: Show user moderation with account active/inactive toggles.
  - `/admin/companies`: Show the employer verification workflow with verification badges.
  - `/admin/jobs` & `/admin/internships`: Show platform-wide moderation and content suspension capabilities.

---

## Summary Wrap-Up for Interviewers
- **Security & Quality**: 300+ passing automated tests, Argon2id password hashing, strict rate limiting, magic-byte file validation, and defense-in-depth security headers.
- **Clean Architecture**: Separation of concerns across FastAPI routers, SQLAlchemy services, and modular React components.
- **Production Readiness**: Prepared Render Blueprint, Vercel SPA rewrites, environment validation, and migration linear verification.
