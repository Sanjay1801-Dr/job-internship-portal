# Full-Stack Job & Internship Portal

[![Phase](https://img.shields.io/badge/Phase-14%20Notifications%20%26%20Email-blue.svg)](https://github.com/)
[![Frontend](https://img.shields.io/badge/Frontend-React%20%7C%20Vite%20%7C%20TailwindCSS-61DAFB.svg)](https://react.dev/)
[![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Uvicorn%20%7C%20Pydantic-009688.svg)](https://fastapi.tiangolo.com/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL-336791.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A modern, production-grade web platform engineered to connect students, job seekers, and recruiters with curated employment and internship opportunities. Built with a clean decoupled architecture featuring **React (Vite) + Tailwind CSS** on the frontend and **FastAPI (Python) + SQLAlchemy** on the backend.

---

## 📌 Project Overview & Objectives

The **Full-Stack Job & Internship Portal** is architected to address inefficiencies in modern recruitment, providing:
- **For Job Seekers**: Direct application workflows, verified company profiles, and transparent compensation packages.
- **For Students**: A dedicated channel for paid summer internships, university co-op cohorts, and mentorship tracks.
- **For Employers & Recruiters**: Verified candidate pipelines, structured application management, and high-visibility listing boards.
- **For Platform Maintainers**: A scalable, modular codebase enforcing clean separation of concerns, robust type safety, and production-ready conventions.

---

## ⚙️ Technology Stack

### Frontend
- **Framework**: [React.js](https://react.dev/) (Single Page Application via [Vite](https://vitejs.dev/))
- **Styling**: [Tailwind CSS](https://tailwindcss.com/) with modern custom tokens, dark mode palette, and glassmorphism
- **Routing**: [React Router DOM](https://reactrouter.com/) (declarative nested routes)
- **HTTP Client**: [Axios](https://axios-http.com/) (configured client with base URLs and interceptors)
- **Icons & Typography**: [Lucide React](https://lucide.dev/), Plus Jakarta Sans, and Inter

### Backend
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (High-performance asynchronous Python REST framework)
- **ASGI Server**: [Uvicorn](https://www.uvicorn.org/) (Fast asynchronous worker process)
- **Data Validation & Settings**: [Pydantic v2](https://docs.pydantic.dev/) & [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- **ORM & Data Layer**: [SQLAlchemy 2.0](https://www.sqlalchemy.org/) *(Prepared for Phase 2)*
- **Database**: [PostgreSQL](https://www.postgresql.org/) *(Prepared for Phase 2)*
- **Testing**: [Pytest](https://docs.pytest.org/) & [HTTPX](https://www.python-httpx.org/) (Asynchronous integration tests)

### Development Environment
- **Operating System**: Windows
- **Editor**: Visual Studio Code
- **Version Control**: Git & GitHub

---

## 🚀 Current Development Status: Phase 14 Completed

This repository represents the completed **PHASE 14 — Notifications & Email System**:
- [x] Initialized root project directory structure and repository configuration (Phase 1).
- [x] Configured backend FastAPI REST service with health check and root endpoints (Phase 1).
- [x] Built frontend Vite React application with responsive Tailwind CSS styling (Phase 1).
- [x] Designed 7 core SQLAlchemy 2.0 database models with relationships, cascades, and constraints (Phase 2).
- [x] Configured Alembic database migrations with PostgreSQL schema definition (Phase 2).
- [x] Built versioned REST API architecture under `/api/v1/` (`health`, `users`, `companies`, `jobs`, `internships`) (Phase 3).
- [x] Implemented dedicated service layer (`user_service`, `company_service`, `job_service`, `internship_service`) (Phase 3).
- [x] Implemented production-quality password hashing using **Argon2id** (`argon2-cffi`) (Phase 4).
- [x] Implemented stateless **JWT** token generation with secure expiration, subject, and role claims (Phase 4).
- [x] Created authentication API endpoints: `/register`, `/login`, `/me`, `/refresh`, `/logout` (Phase 4).
- [x] Enforced role-based access control (`JOB_SEEKER`, `RECRUITER`, `ADMIN`) across API routes (Phase 4).
- [x] Protected employer routes (`jobs`, `internships`, `companies`) ensuring recruiters only modify resources belonging to their affiliated company (Phase 4).
- [x] Designed normalized models for `JobseekerProfile`, `Skill`, `JobseekerSkill`, `Education`, `WorkExperience`, `Project`, and `Certification` (Phase 5).
- [x] Created database migration `a7f8e32c9101_add_jobseeker_profile_module.py` for profile entities (Phase 5).
- [x] Built REST API router under `/api/v1/profile` with 13 endpoints for profile, skills, education, experience, projects, and certifications (Phase 5).
- [x] Implemented a deterministic 0 - 100% profile completion score algorithm with section breakdown (Phase 5).
- [x] Enforced strict candidate-only authorization via `require_job_seeker` and cross-user data isolation (Phase 5).
- [x] Created responsive frontend portfolio management at `/profile` with live strength progress bar, section forms, and route protection (Phase 5).
- [x] Extended `Company` model with corporate identity, location, contact, branding, and social links (Phase 6).
- [x] Implemented normalized `CompanySize` enum (`STARTUP`, `SMALL`, `MEDIUM`, `LARGE`, `ENTERPRISE`) with backwards-compatible range validation (Phase 6).
- [x] Created database migration `c8e19f2a4b3d_add_recruiter_company_fields.py` for company entity updates (Phase 6).
- [x] Built recruiter company endpoints: `/api/v1/companies/me`, `/me/summary`, `/me/completion` with strict ownership checks (Phase 6).
- [x] Implemented deterministic 0 - 100% company profile completion scoring with checklist breakdown (Phase 6).
- [x] Implemented recruiter automatic organization linking upon company creation and cross-company isolation (Phase 6).
- [x] Created public companies directory (`/companies`), public company view (`/company/:id`), and recruiter management dashboard (`/recruiter/company`) (Phase 6).
- [x] Built modular frontend components: `CompanyHeader`, `CompanyForm`, `CompanyCompletion`, `CompanyOverview`, and `CompanySocialLinks` (Phase 6).
- [x] Extended `Job` and `Internship` models with `requirements`, `responsibilities`, `qualifications`, `salary_currency`, `benefits`, `application_deadline`, `is_published`, `stipend_currency`, `start_date` (Phase 7).
- [x] Created database migration `d9f2a81b3c4e_add_job_internship_posting_fields.py` with index on `is_published` (Phase 7).
- [x] Built full posting REST API for `/api/v1/jobs` and `/api/v1/internships` with public pagination and recruiter lifecycle management (`publish`, `unpublish`, `activate`, `deactivate`, `PUT`, `PATCH`, `DELETE`) (Phase 7).
- [x] Enforced strict recruiter ownership: recruiters only create/modify postings for `current_user.company_id` (Phase 7).
- [x] Protected public endpoints: candidates and unauthenticated users see only active and published postings; drafts/closed postings are strictly sequestered (Phase 7).
- [x] Implemented strict salary validation (`salary_min >= 0`, `salary_max >= salary_min`) and negative stipend prevention (Phase 7).
- [x] Built recruiter management views: `/recruiter/jobs` and `/recruiter/internships` with live CRUD forms and lifecycle badges (Phase 7).
- [x] Upgraded public portal views: `/jobs`, `/jobs/:jobId`, `/internships`, `/internships/:internshipId` connected to live APIs (Phase 7).
- [x] Implemented production-grade **Search & Advanced Filtering Module** across `/api/v1/jobs` and `/api/v1/internships` (Phase 8).
- [x] Built case-insensitive keyword matching (`q`) across title, description, requirements, responsibilities, qualifications, location, skills, and company names (Phase 8).
- [x] Implemented multi-facet filters: location (partial matching), city, state, country, employment type, experience level, internship type, company id/name (Phase 8).
- [x] Designed mathematical range-overlap filtering for compensation (`salary_min`, `salary_max`, `stipend_min`, `stipend_max`) with strict non-negative and min-le-max validation (Phase 8).
- [x] Implemented safe whitelist-based sorting (`relevance`, `newest`, `oldest`, `salary`/`stipend`, `title`, `company`) with deterministic secondary tie-breaker (Phase 8).
- [x] Optimized query execution at database level with joined loading (`joinedload`) to prevent N+1 queries (Phase 8).
- [x] Created database migration `e1a3b5c7d9f0_add_search_indexes_and_stipend_range.py` with search performance indexes (Phase 8).
- [x] Upgraded frontend `/jobs` and `/internships` with shareable URL query state (`useSearchParams`), debounced search bar, responsive filter sidebar, mobile drawer, active filter chips, and pagination controls (Phase 8).
- [x] Implemented full **Job & Internship Application System** across `/api/v1/applications` (Phase 9).
- [x] Extended `Application` model with `cover_letter` (up to 10k chars), `withdrawn_at`, `applicant_name_snapshot`, and `applicant_email_snapshot` (Phase 9).
- [x] Created database migration `f2b4c6d8e0a1_add_application_lifecycle_fields.py` with index on `applied_at` (Phase 9).
- [x] Enforced strict role permissions: candidates submit applications; recruiters manage submissions for their company's postings; admins have global oversight (Phase 9).
- [x] Implemented application state machine: `SUBMITTED`, `UNDER_REVIEW`, `SHORTLISTED`, `INTERVIEW`, `ACCEPTED`, `REJECTED`, `WITHDRAWN` with guarded transition rules (Phase 9).
- [x] Enforced duplicate prevention: candidates cannot apply multiple times to the same posting (HTTP 409) while allowing different candidates to apply (Phase 9).
- [x] Enforced server-side deadline checks and public posting validation (HTTP 400/404) (Phase 9).
- [x] Built frontend components: `ApplicationStatusBadge`, `ApplicationForm` modal, candidate applications list at `/applications`, application details at `/applications/:applicationId`, recruiter management at `/recruiter/applications`, and role-aware CTAs on `/jobs/:id` and `/internships/:id` (Phase 9).
- [x] Implemented secure **Resume Upload & Management System** across `/api/v1/resumes` (Phase 10).
- [x] Designed pluggable storage abstraction (`StorageService` and `LocalStorageService`) outside web roots with configurable paths and 5 MB server-side hard limits (Phase 10).
- [x] Extended `Resume` model with storage path, randomized UUID stored filename, file size, mime type, extension, and default flag (Phase 10).
- [x] Created database migration `a3c5e7b9d1f2_add_resume_storage_fields.py` with composite indexes and backward compatibility (Phase 10).
- [x] Implemented strict file validation for PDF (`%PDF-`) and DOCX (valid OOXML zip package) preventing path traversal and spoofing (Phase 10).
- [x] Enforced candidate isolation: job seekers manage only their own resumes (upload, view, set default, replace, delete, download) (Phase 10).
- [x] Integrated resume selection into job/internship application workflow with candidate ownership checks and safe `SET NULL` on delete (Phase 10).
- [x] Implemented recruiter application-scoped resume access: `GET /api/v1/applications/{application_id}/resume` verifying company affiliation without exposing candidate libraries (Phase 10).
- [x] Built frontend resume management: `/resumes` route with upload modal, format validation, default badges, authenticated binary download, and replace workflows (Phase 10).
- [x] Implemented **Application Tracking & Status History** with append-only audit trail (`ApplicationStatusHistory`) and recruiter comments (Phase 11).
- [x] Built **Admin Dashboard & Management Platform** with platform oversight for users, companies, postings, and applications with live metrics (Phase 12).
- [x] Implemented **AI-Powered Career & Opportunity Features** (Phase 13):
  - Extensible NLP text processor with tokenization, TF-IDF vectorization, and cosine similarity.
  - Multi-category skill extraction engine (Programming, Backend, Frontend, Database, AI/ML, Cloud/DevOps) with alias normalization.
  - Secure PDF/DOCX resume text extraction without exposing filesystem paths.
  - Transparent 0–100 resume quality scoring with actionable improvement suggestions.
  - Deterministic, explainable resume-to-opportunity matching (50% skills, 25% content, 15% experience, 10% profile).
  - Detailed skill-gap analysis with matched, missing, and suggested learning areas.
  - Personalized job and internship recommendation engines ranked by match score.
  - Frontend AI Career Assistant dashboard (`/ai`), embedded match score cards on job and internship detail pages, and role-based access control.
- [x] Implemented **Unified Notifications & Email Alert System** (Phase 14):
  - In-app notification engine with `Notification` model, composite indexes, read/unread states, pagination, and direct entity navigation.
  - Granular multi-channel preferences with `NotificationPreference` model (in-app vs email toggles) protecting security-critical alerts from deactivation.
  - Asynchronous `EmailService` utilizing FastAPI `BackgroundTasks`, HTML/plain-text templates, and offline development/test simulation mode (`EMAIL_ENABLED=false`).
  - Automated lifecycle event hooks: application submissions, status updates, withdrawals, job/internship publish/closure, and administrative security actions.
  - REST endpoints at `/api/v1/notifications` (list, unread count, read patch, mark all read) and `/api/v1/notification-preferences` (get, update).
  - Frontend UI components: interactive `NotificationBell` with polling and counter badge, full-page notification center (`/notifications`), and preferences editor (`/settings/notifications`).
  - Strict navigation security: entity-relative routing, zero open-redirect surface, and enforced role/ownership authorization.
- [x] Expanded test suite to **254 automated unit, integration, and security tests** with 100% pass rate.

---

## 📁 Project Architecture & Structure

```
job-internship-portal/
├── frontend/                     # React Single Page Application (Vite)
│   ├── public/                   # Static browser assets
│   ├── src/
│   │   ├── assets/               # Portal graphics and branding icons
│   │   ├── components/           # Reusable UI widgets
│   │   │   ├── ai/               # AI Match and analysis cards
│   │   │   │   └── AIMatchCard.jsx # Explainable match score, skills & suggestions
│   │   │   ├── Navbar.jsx        # Responsive navigation with live status badge
│   │   │   ├── Footer.jsx        # Site footer and phase progress indicator
│   │   │   └── HealthBadge.jsx   # Live backend connectivity monitor
│   │   ├── context/              # Context providers (AuthContext)
│   │   ├── hooks/                # Custom React hooks
│   │   ├── layouts/              # Master layout wrappers
│   │   ├── pages/                # Route page components
│   │   │   ├── AIAssistantPage.jsx # AI career assistant dashboard
│   │   │   ├── HomePage.jsx      # Portal landing page
│   │   │   ├── JobsPage.jsx      # Job directory view
│   │   │   ├── InternshipsPage.jsx # Student internship cohort view
│   │   │   ├── ResumesPage.jsx   # Resume management
│   │   │   └── ...
│   │   ├── routes/               # Route declarations (AppRoutes.jsx)
│   │   ├── services/             # HTTP abstraction layer
│   │   │   ├── aiService.js      # AI analysis, match, and recommendations API client
│   │   │   └── ...
│   │   ├── App.jsx               # Application root
│   │   ├── index.css             # Tailwind CSS & global design system
│   │   └── main.jsx              # DOM entrypoint
│   ├── package.json              # NPM dependencies & scripts
│   └── vite.config.js            # Vite bundler and Tailwind configuration
│
├── backend/                      # FastAPI Python REST Application
│   ├── app/
│   │   ├── ai/                   # AI / NLP Architecture
│   │   │   ├── text_processor.py # Text normalization & TF-IDF similarity
│   │   │   ├── skill_extractor.py# Multi-category skill extraction & aliasing
│   │   │   ├── resume_parser.py  # PDF and DOCX text extraction
│   │   │   ├── resume_analyzer.py# Quality scoring & improvement analysis
│   │   │   ├── job_matcher.py    # Explainable weighted matching & skill-gap
│   │   │   └── recommender.py    # Opportunity recommendation engine
│   │   ├── api/                  # API routers
│   │   │   ├── v1/               # API version 1 endpoints
│   │   │   │   ├── ai.py         # AI analysis, match & recommendation routes
│   │   │   │   └── ...
│   │   ├── core/                 # Central configuration (config.py)
│   │   ├── models/               # SQLAlchemy ORM models
│   │   ├── schemas/              # Pydantic validation schemas (ai.py, etc.)
│   │   ├── services/             # Business logic layer
│   │   │   ├── ai_service.py     # AI service orchestrator
│   │   │   └── ...
│   │   └── main.py               # FastAPI application entrypoint
│   ├── tests/                    # Integration & unit test suite
│   │   ├── test_ai.py            # AI NLP, extraction, matching, and RBAC tests
│   │   └── ...
│   ├── .env.example              # Backend environment template
│   └── requirements.txt          # Python dependencies (scikit-learn, pypdf, python-docx)
│
├── docs/                         # Engineering & architecture documentation
│   └── architecture.md           # System architecture overview
├── .env.example                  # Root environment template
├── .gitignore                    # Global ignore definitions
└── README.md                     # Project documentation
```

---

## 🛠️ Setup Instructions

### Prerequisites
- **Node.js**: v18.0.0 or higher (v24.x recommended)
- **Python**: v3.10 or higher (v3.12 recommended)
- **Git**

---

### 1. Clone & Environment Setup

```bash
# Clone the repository
git clone <repository-url>
cd "job portal"

# Create root environment file (optional convenience)
copy .env.example .env
```

---

### 2. Backend Setup & Run

1. Navigate to the `backend/` directory:
   ```powershell
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```powershell
   # Windows PowerShell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install backend dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```powershell
   copy .env.example .env
   ```

5. Start the FastAPI development server:
   ```powershell
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. Verify endpoints:
   - **Root endpoint**: [http://localhost:8000/](http://localhost:8000/)
     ```json
     {
       "message": "Job & Internship Portal API is running"
     }
     ```
   - **Health check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)
     ```json
     {
       "status": "healthy",
       "service": "Job & Internship Portal API",
       "version": "1.0.0",
       "environment": "development"
     }
     ```
   - **Interactive API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **Alternative Docs (ReDoc)**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

7. Run backend test suite:
   ```powershell
   pytest -v
   ```

---

### 3. Frontend Setup & Run

1. Open a new terminal and navigate to the `frontend/` directory:
   ```powershell
   cd frontend
   ```

2. Install dependencies:
   ```powershell
   npm install
   ```

3. Configure environment variables:
   ```powershell
   copy .env.example .env
   ```

4. Launch Vite development server:
   ```powershell
   npm run dev
   ```

5. Open your browser and navigate to:
   [http://localhost:5173/](http://localhost:5173/)

---

## 🗺️ Routing Map

| Route | View Component | Access Role | Description |
| :--- | :--- | :--- | :--- |
| `/` | `HomePage` | Public | Primary landing page featuring hero section, key metrics, live backend status monitor, and CTAs. |
| `/jobs` | `JobsPage` | Public | Job search and directory view with filter controls and live career listings. |
| `/jobs/:jobId` | `JobDetailsPage` | Public / Role-aware | Comprehensive job details, responsibilities, requirements, compensation, and employer card. |
| `/internships` | `InternshipsPage` | Public | Curated student internship and co-op cohort view with stipend, duration, and eligibility details. |
| `/internships/:internshipId` | `InternshipDetailsPage` | Public / Role-aware | Detailed student internship specifications, learning objectives, and cohort timelines. |
| `/companies` | `CompaniesPage` | Public | Directory of hiring employers with search by name, industry, size, and location. |
| `/company/:companyId` | `CompanyDetailsPage` | Public | Public company profile displaying brand header, mission, contact, and posting statistics. |
| `/login` | `LoginPage` | Public | User authentication entrypoint with JWT issue. |
| `/register` | `RegisterPage` | Public | Account registration portal with role selector (Candidate vs. Recruiter). |
| `/ai` | `AIAssistantPage` | `JOB_SEEKER`, `ADMIN` | AI Career Assistant dashboard: resume analysis, quality score, detected skills, skill-gap analysis, and personalized job & internship recommendations. |
| `/profile` | `ProfilePage` | `JOB_SEEKER` | Candidate profile management: bio, skills, education, experience, projects, certifications, and completion meter. |
| `/resumes` | `ResumesPage` | `JOB_SEEKER` | Candidate resume library: upload, view metadata, set default, replace, delete, and authenticated download. |
| `/applications` | `ApplicationsPage` | `JOB_SEEKER` | Candidate application dashboard with status tabs, withdrawal actions, and direct links to postings. |
| `/applications/:applicationId` | `ApplicationDetailsPage` | `JOB_SEEKER` | Candidate detailed application view: status badge, review timeline, submitted cover letter, and withdrawal. |
| `/recruiter/company` | `CompanyManagementPage` | `RECRUITER`, `ADMIN` | Employer organization management: corporate identity, branding, contact info, and profile strength meter. |
| `/recruiter/jobs` | `RecruiterJobsPage` | `RECRUITER`, `ADMIN` | Recruiter job pipeline dashboard: posting creation, edits, draft saving, publishing, and deactivation. |
| `/recruiter/internships` | `RecruiterInternshipsPage` | `RECRUITER`, `ADMIN` | Recruiter student cohort pipeline: create, update, publish/unpublish, and manage internship listings. |
| `/recruiter/applications` | `RecruiterApplicationsPage` | `RECRUITER`, `ADMIN` | Recruiter hiring pipeline: applicant list, status advancement dropdown, review drawer, and filters. |
| `/admin` | `AdminDashboardPage` | `ADMIN` | Platform overview dashboard with real database metrics, application pipeline stats, and recent activity. |
| `/admin/users` | `AdminUsersPage` | `ADMIN` | User directory with search, role/status filtering, user details modal, and activation/deactivation. |
| `/admin/companies` | `AdminCompaniesPage` | `ADMIN` | Company directory with search, status filtering, details modal, and activation/deactivation. |
| `/admin/jobs` | `AdminJobsPage` | `ADMIN` | Job postings oversight, search, status filtering, details modal, and moderation controls. |
| `/admin/internships` | `AdminInternshipsPage` | `ADMIN` | Internship postings oversight, search, status filtering, details modal, and moderation controls. |
| `/admin/applications` | `AdminApplicationsPage` | `ADMIN` | Global application monitoring across all postings, details modal with attached resume download, and audit history. |
| `/notifications` | `NotificationsPage` | Authenticated | Notification center with category filtering (applications, postings, system), unread tracking, and pagination. |
| `/settings/notifications` | `NotificationPreferencesPage` | Authenticated | Notification preferences management: in-app and email toggles with policy protection for security alerts. |
| `*` | `NotFoundPage` | Public | 404 fallback page. |

---

## 🔮 Future Planned Modules

The project will be delivered in phased milestones:

- **Phase 2 — Database Modeling & Authentication**:
  - PostgreSQL schema design and migrations using Alembic.
  - SQLAlchemy 2.0 ORM models for Users, Profiles, Roles, Jobs, Internships, Applications.
  - JWT authentication, password hashing with bcrypt, and role-based access control (RBAC).
- **Phase 3 — Job & Internship Management**:
  - Employer portal for posting, updating, and archiving job and internship listings.
  - Candidate search with full-text indexing, salary range filters, and remote work filters.
- **Phase 4 — Application Pipeline**:
  - Resume upload and document storage.
  - Application submission, status tracking (Applied, Reviewing, Interviewing, Offered).
  - Recruiter review dashboard with candidate shortlisting.
- **Phase 5 — Notifications & Analytics**:
  - Email alerts and in-app notifications.
  - Applicant tracking metrics and employer hiring analytics.
