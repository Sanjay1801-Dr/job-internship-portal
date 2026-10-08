# Project Architecture — Job & Internship Portal

## 1. System Overview
The Full-Stack Job & Internship Portal is designed as a decoupled, multi-tier web application built to connect candidates (job seekers and students looking for internships) with employers and recruiters.

```
                      +-----------------------------+
                      |   Client Tier (Frontend)    |
                      |   React 19 + Vite + Tailwind|
                      +--------------+--------------+
                                     |
                                REST API (Axios)
                                     |
                                     v
                      +-----------------------------+
                      |   Application Tier (Backend)|
                      |   FastAPI + Pydantic v2     |
                      +--------------+--------------+
                                     |
                          ORM (SQLAlchemy 2.0)
                                     |
                                     v
                      +-----------------------------+
                      |       Data Tier (DB)        |
                      |   PostgreSQL + Alembic      |
                      +-----------------------------+
```

## 2. Phase 2 Database Architecture & Entity Relationships

```mermaid
erDiagram
    USERS ||--o{ RESUMES : owns
    USERS ||--o{ APPLICATIONS : submits
    USERS ||--o{ SAVED_JOBS : saves
    COMPANIES ||--o{ USERS : employs_recruiters
    COMPANIES ||--o{ JOBS : posts
    COMPANIES ||--o{ INTERNSHIPS : hosts
    JOBS ||--o{ APPLICATIONS : receives
    JOBS ||--o{ SAVED_JOBS : bookmarked_in
    INTERNSHIPS ||--o{ APPLICATIONS : receives
    RESUMES ||--o{ APPLICATIONS : attached_to
    APPLICATIONS ||--o{ APPLICATION_STATUS_HISTORY : tracks_history
    USERS ||--o{ APPLICATION_STATUS_HISTORY : logs_status_changes

    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        enum role
        string phone
        string profile_image
        boolean is_active
        boolean is_verified
        int company_id FK
        datetime created_at
        datetime updated_at
    }

    COMPANIES {
        int id PK
        string name
        text description
        string website
        string industry
        string company_size
        string location
        string logo_url
        datetime created_at
        datetime updated_at
    }

    JOBS {
        int id PK
        int company_id FK
        string title
        text description
        string location
        string employment_type
        string experience_level
        decimal salary_min
        decimal salary_max
        json skills
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    INTERNSHIPS {
        int id PK
        int company_id FK
        string title
        text description
        string location
        string duration
        string stipend
        json skills
        string internship_type
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    APPLICATIONS {
        int id PK
        int user_id FK
        int job_id FK
        int internship_id FK
        int resume_id FK
        enum status
        datetime applied_at
        datetime updated_at
    }

    RESUMES {
        int id PK
        int user_id FK
        string file_name
        string file_url
        string file_type
        boolean is_primary
        datetime uploaded_at
        datetime updated_at
    }

    SAVED_JOBS {
        int id PK
        int user_id FK
        int job_id FK
        datetime created_at
    }

    APPLICATION_STATUS_HISTORY {
        int id PK
        int application_id FK
        string old_status
        string new_status
        int changed_by_id FK
        datetime changed_at
        text comment
    }
```

## 3. Directory Structure

```
job-internship-portal/
├── frontend/             # React SPA (Vite, React Router, Tailwind, Axios)
│   ├── public/           # Static assets
│   ├── src/
│   │   ├── assets/       # Media, images, SVGs
│   │   ├── components/   # Reusable UI & layout components
│   │   ├── context/      # React contexts (Auth, Theme)
│   │   ├── hooks/        # Custom React hooks
│   │   ├── layouts/      # Page layout wrappers (e.g. MainLayout)
│   │   ├── pages/        # Route page views (Home, Jobs, Internships, Login, Register)
│   │   ├── routes/       # React Router route definitions
│   │   ├── services/     # Axios API client & endpoints
│   │   ├── utils/        # Helper functions & formatters
│   │   ├── App.jsx       # Root application component
│   │   ├── index.css     # Tailwind CSS styles & design tokens
│   │   └── main.jsx      # Entry point
│   ├── .env.example      # Frontend environment variable template
│   ├── package.json      # Dependencies and scripts
│   └── vite.config.js    # Vite configuration
│
├── backend/              # FastAPI REST backend
│   ├── alembic/          # Database migrations engine
│   │   ├── versions/     # Migration revisions
│   │   │   └── 0dd1ef6062fe_initial_schema.py
│   │   └── env.py        # Alembic environment runner
│   ├── alembic.ini       # Alembic CLI configuration
│   ├── app/
│   │   ├── api/          # Route handlers & endpoints (v1 health, auth, users, etc.)
│   │   │   └── v1/       # Version 1 API routers
│   │   │       ├── auth.py        # Authentication & session router
│   │   │       ├── profile.py     # Jobseeker profile & portfolio router
│   │   │       ├── health.py      # Microservice health check
│   │   │       ├── users.py       # User profile operations
│   │   │       ├── companies.py   # Employer profiles
│   │   │       ├── jobs.py        # Career opportunities
│   │   │       └── internships.py # Student cohorts
│   │   ├── core/         # Settings, security, config
│   │   │   ├── config.py # BaseSettings & environment variables
│   │   │   └── security.py # Argon2 hashing & JWT encoding/decoding
│   │   ├── database/     # DB engine, sessionmaker, base, init_db
│   │   │   ├── base.py   # Declarative Base
│   │   │   ├── session.py# Engine & get_db dependency
│   │   │   └── init_db.py# Safe table creation utility
│   │   ├── models/       # SQLAlchemy 2.0 ORM models
│   │   │   ├── user.py
│   │   │   ├── profile.py    # JobseekerProfile, Skill, Education, Experience, Project, Certification
│   │   │   ├── company.py
│   │   │   ├── job.py
│   │   │   ├── internship.py
│   │   │   ├── application.py
│   │   │   ├── resume.py
│   │   │   └── saved_job.py
│   │   ├── schemas/      # Pydantic v2 validation DTOs
│   │   │   ├── auth.py   # Registration, login, token schemas
│   │   │   ├── profile.py# Profile, skills, education, experience, project schemas
│   │   │   ├── user.py
│   │   │   ├── company.py
│   │   │   ├── job.py
│   │   │   ├── internship.py
│   │   │   ├── application.py
│   │   │   ├── resume.py
│   │   │   └── saved_job.py
│   │   ├── services/     # Business logic layer
│   │   │   ├── auth_service.py
│   │   │   ├── profile_service.py
│   │   │   ├── user_service.py
│   │   │   ├── company_service.py
│   │   │   ├── job_service.py
│   │   │   └── internship_service.py
│   │   ├── utils/        # Utility functions
│   │   └── main.py       # FastAPI application entrypoint
│   ├── tests/            # Test suite (pytest)
│   │   ├── test_api.py
│   │   ├── test_auth.py
│   │   ├── test_database.py
│   │   ├── test_profile.py
│   │   ├── test_schemas.py
│   │   └── test_v1_api.py
│   ├── requirements.txt  # Python backend dependencies
│   └── .env.example      # Backend environment variable template
│
├── docs/                 # Documentation & architectural diagrams
├── .gitignore            # Git ignore specification
├── .env.example          # Root environment template
└── README.md             # Project documentation and developer guide
```

## 4. Completed Phases

### Phase 5 — Jobseeker Profile Module
- **Phase 5 Goal**: Jobseeker Profile Module.
- **Data Models**:
  - `JobseekerProfile`: Personal bio, headline, location, contact, and portfolio links.
  - `Skill` & `JobseekerSkill`: Normalized skills with proficiency tiers and years of experience.
  - `Education`: Degree, institution, field of study, timeline, and academic standing.
  - `WorkExperience`: Employment history with company, role, type, dates, and accomplishments.
  - `Project`: Portfolio projects with technologies, repository link, and live demonstration URL.
  - `Certification`: Industry credentials, issuing authority, timeline, and verification URL.
- **RESTful Endpoints** under `/api/v1/profile`:
  - Profile: `GET /me`, `POST /`, `PUT /me`, `DELETE /me`
  - Subsections: CRUD for skills, education, experience, projects, and certifications.
  - Completion: `GET /me/completion` returning a 0 - 100% deterministic profile strength score.

### Phase 6 — Recruiter & Company Module
- **Phase 6 Goal**: Recruiter & Company Management Module.
- **Data Model Enhancements**:
  - `Company`:
    - `id` (PK), `name` (Unique, Indexed), `legal_name`, `description`, `industry`, `company_size`, `founded_year`.
    - Location & Contact: `website`, `email`, `phone`, `location`, `city`, `state`, `country`.
    - Branding & Social: `logo_url`, `linkedin_url`, `github_url`, `twitter_url`.
    - Operational status: `is_active` (Boolean), `created_at`, `updated_at`.
    - Relationships: `recruiters` (`User.company_id`), `jobs`, `internships`.
  - `CompanySize` Enum: `STARTUP` (1-10), `SMALL` (11-50), `MEDIUM` (51-200), `LARGE` (201-1000), `ENTERPRISE` (1000+).
- **Recruiter-Company Relationship & Authorization Matrix**:
  - `JOB_SEEKER`: Can browse public company directory (`GET /api/v1/companies`) and view public company profiles (`GET /api/v1/companies/{id}`). Strictly prohibited from creating, modifying, or deleting companies (`HTTP 403`).
  - `RECRUITER`: Can create an employer profile (`POST /api/v1/companies`) if not already associated (auto-links recruiter). Can view and update their own company via `/api/v1/companies/me` or `/api/v1/companies/{id}`. Prohibited from modifying or deleting another recruiter's company (`HTTP 403`). Cannot create duplicate company associations (`HTTP 409`).
  - `ADMIN`: Full management capability across all company records.
- **Company Profile Completion Algorithm**:
  - Deterministic 0% - 100% weighted score:
    - Company Name: 15%
    - Description: 15%
    - Industry: 10%
    - Company Size: 10%
    - Website: 10%
    - Location (location or city): 10%
    - Logo URL: 10%
    - Founded Year: 5%
    - Social Links (LinkedIn, GitHub, or Twitter): 5%
    - Contact Information (email or phone): 10%
    - Total: 100%
  - Returns percentage, completed sections list, and missing sections checklist.
- **Company Summary Dashboard**:
  - Endpoint `GET /api/v1/companies/me/summary` provides company metadata, profile completion, and counts of active job postings, internship cohorts, and affiliated recruiting team members.
- **RESTful Endpoints** under `/api/v1/companies`:
  - `GET /api/v1/companies` (Public, paginated, filtered by name, industry, size, location, active status)
  - `GET /api/v1/companies/{company_id}` (Public company details)
  - `GET /api/v1/companies/me` (Recruiter own company profile)
  - `GET /api/v1/companies/me/summary` (Recruiter dashboard summary stats)
  - `GET /api/v1/companies/me/completion` (Recruiter completion score and checklist)
  - `POST /api/v1/companies` (Recruiter / Admin company creation)
  - `PUT /api/v1/companies/me` & `PATCH /api/v1/companies/me` (Recruiter update own company)
  - `PUT /api/v1/companies/{company_id}` & `PATCH /api/v1/companies/{company_id}` (Protected update by ID)
  - `DELETE /api/v1/companies/{company_id}` (Protected cascade delete)
- **Alembic Database Migration**:
  - Revision `c8e19f2a4b3d_add_recruiter_company_fields.py` chained on `a7f8e32c9101`.
- **Frontend Architecture**:
  - `/companies`: Public directory with live search and filter controls.
  - `/company/:companyId`: Public employer profile with brand overview, contact details, and statistics.
  - `/recruiter/company`: Protected recruiter dashboard with onboarding form (if unlinked) and profile management with strength meter.
  - Modular components: `CompanyHeader`, `CompanyForm`, `CompanyCompletion`, `CompanyOverview`, `CompanySocialLinks`.
- **Automated Test Suite**:
  - **68 unit and integration tests passing** covering all public, recruiter, admin, validation, completion, and cross-company isolation rules.

### Phase 7 — Job & Internship Posting Module
- **Phase 7 Goal**: Job & Internship Posting Module.
- **Data Model Enhancements**:
  - `Job`:
    - Extended fields: `requirements` (Text), `responsibilities` (Text), `qualifications` (Text), `salary_currency` (String default "USD"), `benefits` (JSON), `application_deadline` (DateTime tz-aware), `is_published` (Boolean indexed default True).
    - Existing fields retained: `id`, `company_id` (FK), `title`, `description`, `location`, `employment_type`, `experience_level`, `salary_min`, `salary_max`, `skills`, `is_active`, `created_at`, `updated_at`.
  - `Internship`:
    - Extended fields: `requirements` (Text), `responsibilities` (Text), `stipend_currency` (String default "USD"), `start_date` (DateTime tz-aware), `application_deadline` (DateTime tz-aware), `is_published` (Boolean indexed default True).
    - Existing fields retained: `id`, `company_id` (FK), `title`, `description`, `location`, `duration`, `stipend`, `skills`, `internship_type`, `is_active`, `created_at`, `updated_at`.
- **Posting Lifecycle & Public Visibility Rules**:
  - **DRAFT** (`is_published=False`):
    - Visible and editable only by the posting company's recruiters and platform admins.
    - Completely sequestered from public listings and unauthenticated candidate searches.
  - **PUBLISHED & ACTIVE** (`is_published=True` and `is_active=True`):
    - Discoverable on public portal views (`/jobs`, `/internships`) and detail views.
    - Full transparency with nested employer summary (`CompanySummaryNested`).
  - **CLOSED / INACTIVE** (`is_active=False`):
    - Hidden from active candidate listings.
    - Accessible by company recruiters for archival, performance analysis, or reactivating.
- **Recruiter Authorization & Company Isolation**:
  - Strict ownership validation enforced at service and API boundary: `current_user.company_id == posting.company_id`.
  - `company_id` is automatically derived from the authenticated recruiter's session—never trusted from arbitrary client request payloads.
  - Recruiters without an affiliated company are rejected with `HTTP 403 Forbidden`.
  - Recruiters attempting to mutate (edit, publish, unpublish, activate, deactivate, delete) another company's posting receive `HTTP 403 Forbidden`.
  - Platform administrators have global management access.
  - Jobseekers attempting to mutate postings receive `HTTP 403 Forbidden`.
- **Validation Rules**:
  - Job: `title` and `description` required; `salary_min >= 0`, `salary_max >= 0`, and `salary_max >= salary_min` enforced via Pydantic validators.
  - Internship: `title`, `description`, and `duration` required; negative stipend amounts strictly rejected.
- **RESTful Endpoints**:
  - Jobs (`/api/v1/jobs`):
    - `GET /api/v1/jobs` (Public, paginated, filtered to published + active)
    - `GET /api/v1/jobs/{job_id}` (Public if published + active; recruiter/admin access if draft/inactive)
    - `GET /api/v1/jobs/my-company` (Recruiter listings for affiliated company)
    - `POST /api/v1/jobs` (Recruiter create with automatic company derivation)
    - `PUT /api/v1/jobs/{job_id}` & `PATCH /api/v1/jobs/{job_id}` (Recruiter update own posting)
    - `POST /api/v1/jobs/{job_id}/publish` & `POST /api/v1/jobs/{job_id}/unpublish`
    - `POST /api/v1/jobs/{job_id}/activate` & `POST /api/v1/jobs/{job_id}/deactivate`
    - `DELETE /api/v1/jobs/{job_id}` (Recruiter delete own posting)
  - Internships (`/api/v1/internships`):
    - `GET /api/v1/internships` (Public, paginated, published + active)
    - `GET /api/v1/internships/{internship_id}` (Public / Role-aware detail)
    - `GET /api/v1/internships/my-company` (Recruiter cohort listings)
    - `POST /api/v1/internships` (Recruiter create with automatic company derivation)
    - `PUT /api/v1/internships/{internship_id}` & `PATCH /api/v1/internships/{internship_id}`
    - `POST /api/v1/internships/{internship_id}/publish` & `POST /api/v1/internships/{internship_id}/unpublish`
    - `POST /api/v1/internships/{internship_id}/activate` & `POST /api/v1/internships/{internship_id}/deactivate`
    - `DELETE /api/v1/internships/{internship_id}` (Recruiter delete own internship)
- **Alembic Database Migration**:
  - Revision `d9f2a81b3c4e_add_job_internship_posting_fields.py` chained on `c8e19f2a4b3d`.
- **Frontend Architecture**:
  - `/recruiter/jobs`: Full recruiter management dashboard with modal creation/editing form, live publication toggle, activation toggle, deletion confirmation, and status indicators.
  - `/recruiter/internships`: Full recruiter cohort management dashboard with modal form, lifecycle toggles, and duration/stipend cards.
  - `/jobs` & `/jobs/:jobId`: Live candidate career opening directory and full job detail view with compensation badges, responsibilities, requirements, and hiring company summary.
  - `/internships` & `/internships/:internshipId`: Live candidate student opportunities directory and detail view.
  - Modular UI widgets: `PostingStatusBadge`, `JobForm`, `InternshipForm`.
- **Automated Test Suite**:
  - **77 unit and integration tests passing** covering job & internship visibility, lifecycle transitions, cross-company isolation, input validation, role permissions, and admin access.

### Phase 8 — Search & Advanced Filtering Module
- **Phase 8 Goal**: Production-quality Search & Advanced Filtering Module for jobs and internships with database-level querying, multi-facet filtering, safe sorting, pagination, and shareable URL query state.
- **Search Capabilities**:
  - **Multi-Field Keyword Search (`q`)**:
    - Jobs: case-insensitive `ILIKE` across `title`, `description`, `requirements`, `responsibilities`, `qualifications`, `location`, `skills`, and associated `Company.name`.
    - Internships: case-insensitive `ILIKE` across `title`, `description`, `requirements`, `responsibilities`, `location`, `skills`, and associated `Company.name`.
    - Safe SQLAlchemy expressions preventing any raw SQL injection.
  - **Location & Regional Search**:
    - Direct location partial matching on posting location (`location ILIKE %query%`).
    - Dedicated filters: `city`, `state`, `country` checked across posting or company records.
  - **Facet Filters**:
    - Employment Type: validated enum (`FULL_TIME`, `PART_TIME`, `CONTRACT`, `INTERNSHIP`, `FREELANCE`, `REMOTE`).
    - Experience Level: validated enum (`ENTRY`, `MID`, `SENIOR`, `LEAD`).
    - Internship Type: validated enum (`FULL_TIME`, `PART_TIME`, `REMOTE`, `HYBRID`, `SUMMER`, `CO_OP`).
    - Company: `company_id` (integer) and `company_name` (case-insensitive partial matching).
    - Skills: comma-separated list supporting OR semantics (e.g. `python,javascript,sql`).
  - **Compensation Range Overlap Filtering**:
    - Job Salary: `salary_min` ensures `Job.salary_max >= salary_min` or `Job.salary_min >= salary_min`; `salary_max` ensures `Job.salary_min <= salary_max`.
    - Internship Stipend: `stipend_min` and `stipend_max` evaluated against parsed `Internship.stipend_min` / `Internship.stipend_max` numeric columns.
    - Validation: non-negative values required (`>= 0`), and `min <= max` strictly enforced (HTTP 422 on violation).
  - **Safe Whitelist Sorting**:
    - Allowed fields: `relevance`, `newest`, `oldest`, `salary`/`stipend`, `title`, `company`.
    - Allowed orders: `asc`, `desc`.
    - Whitelist mapped directly to SQLAlchemy expressions; default is `newest desc`.
    - Secondary tie-breaker on `id desc` ensures deterministic page boundaries without jitter.
  - **Pagination**:
    - Strict boundary validation: `page >= 1`, `1 <= page_size <= 100`.
    - Returns standardized pagination metadata: `items`, `page`, `page_size`, `total`, `total_pages`/`pages`.
- **Database Query Optimization**:
  - Joined loading (`joinedload(Job.company)`) ensures 0 N+1 queries when returning nested company summaries.
  - Filtering and pagination happen 100% at the database level (`COUNT` query + `LIMIT`/`OFFSET` query).
  - Added indexes in migration `e1a3b5c7d9f0_add_search_indexes_and_stipend_range.py`:
    - `ix_jobs_created_at`
    - `ix_jobs_application_deadline`
    - `ix_internships_created_at`
    - `ix_internships_application_deadline`
    - `ix_internships_stipend_min`
- **Frontend Architecture**:
  - Shareable URL state synchronized via React Router's `useSearchParams`. Refreshing, bookmarking, or sharing URLs preserves full filter/sort/pagination state.
  - Modular search components in `src/components/search/`:
    - `JobSearchBar`: Dual-input search with keyword and location inputs.
    - `JobFilters`: Desktop sidebar and mobile modal with facets for employment type, experience level, salary range, skills, and company name.
    - `InternshipFilters`: Sidebar and modal with facets for internship type, stipend range, skills, and company name.
    - `ActiveFilterChips`: Dismissible chips displaying active filters with a one-click "Clear all" action.
    - `PaginationControls`: Page numbers, previous/next buttons, and items summary.
    - `SearchEmptyState`: Engaging no-results visual feedback with reset action.
  - Upgraded `/jobs` and `/internships` pages with loading spinners, result counts ("X jobs found"), and sorting selectors.
- **Automated Test Suite**:
  - **87 unit, integration, and search facet tests passing** (100% pass rate) including all 37 Phase 8 search criteria across jobs and internships.

### Phase 9 — Job & Internship Application System
- **Phase 9 Goal**: Core job and internship candidate submission and recruiter application management workflow.
- **Data Model Enhancements (`Application`)**:
  - `cover_letter` (`Text`, nullable): Optional candidate statement (validated up to 10,000 characters).
  - `applicant_name_snapshot` (`String(255)`, nullable): Immutable historical record of applicant full name at submission time.
  - `applicant_email_snapshot` (`String(255)`, nullable): Immutable record of applicant email at submission time.
  - `withdrawn_at` (`DateTime(timezone=True)`, nullable): Timestamp recorded when candidate withdraws their submission.
  - `created_at`: Synonym mapped to `applied_at` for uniform datetime semantics across ORM models.
  - Single-target XOR constraint (`ck_application_target_exclusive`) and database uniqueness constraints (`uq_user_job_application`, `uq_user_internship_application`) strictly enforced.
- **Application Status Lifecycle State Machine**:
  - `SUBMITTED`: Default starting status upon creation.
  - `UNDER_REVIEW`: Screening state set by company recruiter.
  - `SHORTLISTED`: Advanced candidate status.
  - `INTERVIEW`: Scheduled for technical or behavioral rounds.
  - `ACCEPTED` / `SELECTED`: Offer extended and accepted.
  - `REJECTED`: Finalized rejection (allows transition to `UNDER_REVIEW` if candidate is reconsidered).
  - `WITHDRAWN`: Finalized candidate withdrawal; terminal state preventing recruiter status manipulation.
- **Ownership & Authorization Rules**:
  - **Candidate (Jobseeker)**:
    - May only submit applications to active, published postings before the application deadline (`HTTP 400` on expired deadline, `HTTP 404` on inactive/draft).
    - Cannot apply multiple times to the same posting (`HTTP 409 Conflict`).
    - Can only view their own personal applications (`user_id == current_user.id`).
    - Can only withdraw their own non-finalized applications (`HTTP 403` on foreign, `HTTP 400` if already finalized).
  - **Recruiter**:
    - Can only view applications belonging to their affiliated employer (`current_user.company_id == posting.company_id`). Foreign company applications return `HTTP 403 Forbidden`.
    - Can update application status within allowed state transitions.
  - **Administrator**:
    - Global cross-company read and management oversight.
- **Alembic Database Migration**:
  - Revision `f2b4c6d8e0a1_add_application_lifecycle_fields.py` chained on `e1a3b5c7d9f0`.
  - Added columns `cover_letter`, `applicant_name_snapshot`, `applicant_email_snapshot`, `withdrawn_at`, and index `ix_applications_applied_at`.
- **Frontend Architecture**:
  - `ApplicationStatusBadge`: Accessible, color-coded badges for all application lifecycle states.
  - `ApplicationForm`: Candidate modal with posting summary, character-counter textarea (up to 10,000 characters), and validation.
  - `JobDetailsPage` & `InternshipDetailsPage`: Role-aware CTAs ("Login to Apply", "Viewing as Recruiter", "Application Submitted", or "Apply for Position").
  - `/applications` (`ApplicationsPage`): Jobseeker application dashboard with status filter tabs, withdrawal actions, and direct links to postings.
  - `/applications/:applicationId` (`ApplicationDetailsPage`): Full application inspection with submission timeline, cover letter, and withdrawal options.
  - `/recruiter/applications` (`RecruiterApplicationsPage`): Recruiter candidate pipeline table with status advancement dropdowns, applicant details drawer, and pagination.
- **Automated Test Suite**:
  - **99 unit, integration, and security tests passing** (100% pass rate) covering all 30 Phase 9 application workflow test criteria.

### Phase 10 — Resume Upload & Management System
- **Phase 10 Goal**: Secure, production-ready resume upload, management, and application integration for candidates and recruiters.
- **Storage Architecture**:
  - Pluggable storage abstraction (`StorageService` protocol) implemented via `LocalStorageService`.
  - Configurable storage root via `RESUME_STORAGE_PATH` (default: `./storage/resumes`) and `MAX_RESUME_SIZE_MB` (default: 5).
  - Designed for seamless future replacement with cloud object storage (AWS S3, Google Cloud Storage) without domain refactoring.
  - Storage is strictly isolated outside static web roots. Direct public file URLs are forbidden.
  - Physical files are stored using safe internal random UUID filenames (`<uuid>.pdf` / `<uuid>.docx`) to prevent path traversal, filename collisions, and overwriting.
  - Original filenames are retained purely as database metadata.
- **File Validation & Security Engine**:
  - **Allowed Extensions**: `.pdf`, `.docx`
  - **Allowed MIME Types**: `application/pdf`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document` (plus valid client DOCX variants).
  - **Magic Byte / Signature Verification**:
    - PDF: verified to start with binary signature `%PDF-`.
    - DOCX: verified as a valid Office Open XML ZIP package containing Word XML components (`word/document.xml` or `[Content_Types].xml`).
  - **Strict Rejections**: `.exe`, `.js`, `.py`, `.zip`, `.html`, `.png`, `.jpg`, `.txt`, and corrupted/spoofed files are rejected (`HTTP 422`).
  - **Enforced File Size Limit**: Server-side hard cap of 5 MB (`HTTP 413 Payload Too Large`).
  - **Atomic File / DB Consistency**: If database insertion or commit fails, newly written physical files are immediately cleaned up. In replacement workflows, old physical files are deleted only after the new file has successfully saved and committed.
- **Data Model Enhancements (`Resume`)**:
  - `original_filename` (`String(255)`, not null): Candidate's original sanitized document name.
  - `stored_filename` (`String(255)`, not null): Internal unique UUID storage filename.
  - `storage_path` (`String(1024)`, not null): Relative storage path within storage root.
  - `file_size` (`Integer`, default 0): File size in bytes.
  - `mime_type` (`String(100)`, default 'application/pdf'): Verified MIME content type.
  - `file_extension` (`String(20)`, default '.pdf'): Lowercase file extension with leading dot.
  - `is_default` (`Boolean`, default false): Primary default resume indicator for applications.
  - `created_at`: Synonym mapped to `uploaded_at`.
  - Indexes: `ix_resumes_user_id`, `ix_resumes_is_default`, `ix_resumes_uploaded_at`, `ix_resumes_user_uploaded_at`.
  - 100% backward compatibility maintained with legacy Phase 2 schema (`file_name`, `file_url`, `file_type`, `is_primary`, `uploaded_at`).
- **Default Resume Strategy**:
  - First resume uploaded by a candidate automatically receives `is_default = True`.
  - Switching default atomically sets `is_default = False` on all other resumes belonging to the candidate in a single transaction.
  - At most one default resume exists per candidate.
- **Application Integration & SET NULL Deletion Safety**:
  - Job and internship applications accept optional `resume_id` referencing a resume.
  - Backend strictly verifies candidate ownership (`resume.user_id == current_user.id`). Client cannot attach foreign resumes (`HTTP 400`).
  - Safe relationship with `ondelete="SET NULL"`: Deleting a candidate resume never deletes or corrupts submitted applications. Foreign keys are safely cleared to `NULL` while application history remains intact.
- **Recruiter Scoped Resume Access Control**:
  - Recruiters CANNOT browse or search candidate resume libraries.
  - Candidate endpoint `GET /api/v1/resumes/{resume_id}/download` is strictly owner-only (`HTTP 403` for recruiters).
  - Recruiter resume access is exclusively application-scoped via `GET /api/v1/applications/{application_id}/resume`:
    - Verifies current user is a recruiter affiliated with the posting employer (`company_id == posting.company_id`) or admin.
    - Verifies a resume was submitted with that specific application.
    - Foreign recruiters attempting download receive `HTTP 403 Forbidden`.
- **Alembic Database Migration**:
  - Revision `a3c5e7b9d1f2_add_resume_storage_fields.py` chained on `f2b4c6d8e0a1`.
  - Upgrades `resumes` table with storage and metadata columns, backfills from legacy fields, and establishes composite indexes.
- **Frontend Architecture**:
  - `resumeService`: Authenticated Axios requests for upload, list, replace, delete, default toggling, and binary blob downloads.
  - `/resumes` (`ResumesPage`): Jobseeker resume dashboard with file format badges, size indicators, default star badge, and empty state.
  - `ResumeUploadModal`: Drag-and-drop file upload modal with client-side 5 MB validation, format validation, and replace mode.
  - `ResumeCard`: Card component providing download, set default, replace, and safe delete confirmation.
  - `ApplicationForm`: Candidate modal with resume selection radio list, default badge, file size, "No resume" option, and direct link to manage resumes.
  - `ApplicationDetailsPage`: Displays attached resume card with file metadata and authenticated download button.
  - `RecruiterApplicationsPage`: Recruiter candidate detail modal displays attached resume metadata with authenticated `[Download Resume]` button.
  - `Navbar`: Added "My Resumes" navigation link for `JOB_SEEKER` and upgraded system badge to `Phase 10`.
- **Automated Test Suite**:
  - **127 unit, integration, and security tests passing** (100% pass rate) with 28 comprehensive Phase 10 test criteria covering upload validation, magic bytes, ownership isolation, default switching, replace/delete safety, and recruiter company access control.

### Phase 11 Part 1 — Application Tracking: Backend, Status History & APIs
- **Phase 11 Part 1 Goal**: Immutable status audit trail, centralized transition validation, recruiter comments, candidate withdrawal reasons, and enhanced tracking APIs.
- **Data Model (`ApplicationStatusHistory`)**:
  - `id` (`Integer`, PK, autoincrement): Unique status event identifier.
  - `application_id` (`Integer`, FK -> `applications.id` on delete CASCADE, indexed): Target application.
  - `old_status` (`String(50)`, nullable): Previous application status (`None` for initial creation).
  - `new_status` (`String(50)`, not null): Updated application status.
  - `changed_by_id` (`Integer`, FK -> `users.id` on delete SET NULL, indexed): Actor performing the transition.
  - `changed_at` (`DateTime(timezone=True)`, server_default=now(), indexed): Audit timestamp.
  - `comment` (`Text`, nullable): Recruiter status note or candidate withdrawal reason (validated up to 1,000 characters).
  - Relationship on `Application`: `status_history` (`order_by="ApplicationStatusHistory.changed_at.asc(), ApplicationStatusHistory.id.asc()"`).
  - Append-only design: No update or deletion APIs exist for audit history records.
- **Status Transition Rules & Lifecycle Guardrails**:
  - **Initial Submission**:
    - Automatically records initial history entry (`old_status=None`, `new_status=SUBMITTED`, `changed_by_id=candidate.id`).
  - **Recruiter Status Advancement**:
    - Normal progression: `SUBMITTED` -> `UNDER_REVIEW` -> `SHORTLISTED` -> `INTERVIEW` -> `ACCEPTED`.
    - Active rejection: `SUBMITTED` -> `REJECTED`, `UNDER_REVIEW` -> `REJECTED`, `SHORTLISTED` -> `REJECTED`, `INTERVIEW` -> `REJECTED`.
    - Reopening: `REJECTED` -> `UNDER_REVIEW` allowed for candidate reconsideration.
    - Terminal restrictions: `ACCEPTED` cannot transition to other statuses.
    - Same-status rejection: Attempting to transition to the current status returns `HTTP 400 Bad Request`.
    - Recruiter cannot manually set `status="WITHDRAWN"` via `PATCH /status` (`HTTP 400`).
  - **Candidate Withdrawal**:
    - Controlled exclusively by candidate via `POST /api/v1/applications/{application_id}/withdraw`.
    - Optional withdrawal reason (max 1,000 characters) recorded in audit history.
    - Terminal statuses (`ACCEPTED`, `SELECTED`, `REJECTED`) and already `WITHDRAWN` applications cannot be withdrawn (`HTTP 400`).
    - Recruiters and foreign candidates cannot withdraw (`HTTP 403`).
- **Authorization & Scoped Access Control**:
  - **Candidate (Jobseeker)**:
    - Can only view details and audit history for their own applications (`user_id == current_user.id`). Foreign requests return `HTTP 403 Forbidden`.
  - **Recruiter**:
    - Can only view details, audit history, and update status for applications belonging to their company (`current_user.company_id == posting.company_id`). Foreign company requests return `HTTP 403 Forbidden`.
  - **Administrator**:
    - Global review oversight across applications and status histories.
- **Tracking & History APIs**:
  - `GET /api/v1/applications/{application_id}/history`: Returns safe chronological list of `StatusHistoryItem` (id, old_status, new_status, changed_by, changed_at, comment).
  - `PATCH /api/v1/applications/{application_id}/status`: Recruiter status transition endpoint accepting optional `comment` (max 1,000 characters). Returns updated application with `latest_status_change` and `status_history`.
  - `POST /api/v1/applications/{application_id}/withdraw`: Candidate withdrawal endpoint accepting optional `reason` (max 1,000 characters). Returns updated application.
  - `GET /api/v1/applications/{application_id}`: Returns enriched `ApplicationResponse` including `latest_status_change` and full `status_history`.
  - `GET /api/v1/applications/me`: Candidate tracking query supporting status filtering (`status=...`) and pagination (`page`, `page_size`).
  - `GET /api/v1/applications/company`: Recruiter tracking query supporting database-level filtering by `status`, `job_id`, `internship_id` (and query aliases `job`, `internship`), `application_type`, and pagination.
- **Alembic Database Migration**:
  - Revision `b4d6f8a0c2e3_add_application_status_history.py` chained on `a3c5e7b9d1f2`.
  - Creates table `application_status_history` with foreign key constraints, column indexes, and composite index `ix_application_status_history_app_changed`.
- **Automated Test Suite**:
  - **149 unit, integration, and security tests passing** (100% pass rate) with 22 new Phase 11 Part 1 tests in `backend/tests/test_application_tracking.py`.

### Phase 12 — Admin Dashboard & Platform Oversight
- **Phase 12 Goal**: Comprehensive, production-grade administrative dashboard and management platform for oversight of users, companies, job postings, internships, and candidate applications with real aggregated database metrics and secure moderation controls.
- **Admin Authorization & RBAC Guardrails**:
  - Uses existing `UserRole.ADMIN` with FastAPI dependency `require_admin` (`dependencies=[Depends(require_admin)]`).
  - Jobseekers and recruiters receive `HTTP 403 Forbidden` on all `/api/v1/admin/*` endpoints.
  - Frontend route protection enforces `allowedRoles={['ADMIN']}` using `<ProtectedRoute>`.
  - Self-deactivation prevention: Admins cannot deactivate their own administrative accounts (`HTTP 400 Bad Request`).
  - Deactivated user enforcement: Deactivated accounts are blocked at token authentication (`HTTP 403 Forbidden`).
- **Admin API Endpoints (`/api/v1/admin`)**:
  - `GET /api/v1/admin/dashboard/stats`: Returns real database aggregations:
    - User counts: `total_users`, `total_jobseekers`, `total_recruiters`
    - Company counts: `total_companies`
    - Posting counts: `total_jobs`, `active_jobs`, `published_jobs`, `total_internships`, `active_internships`, `published_internships`
    - Application totals: `total_applications` and status breakdowns (`submitted_applications`, `under_review_applications`, `shortlisted_applications`, `interview_applications`, `accepted_applications`, `rejected_applications`, `withdrawn_applications`).
  - `GET /api/v1/admin/dashboard/recent-activity`: Top 10 latest records across user registrations, jobs, internships, and candidate applications.
  - `GET /api/v1/admin/users`: User directory with pagination, search by name/email, role filtering (`JOB_SEEKER`, `RECRUITER`, `ADMIN`), and active/inactive status filtering.
  - `GET /api/v1/admin/users/{user_id}`: Full role-aware profile details (candidate profile/skills/education/experience or recruiter company association) without password hashes or sensitive tokens.
  - `PATCH /api/v1/admin/users/{user_id}/status`: Activate or deactivate user accounts.
  - `GET /api/v1/admin/companies`: Company directory with search, active/inactive filtering, and pagination.
  - `GET /api/v1/admin/companies/{company_id}`: Company profile with recruiter affiliations, active job count, active internship count, and completion score.
  - `PATCH /api/v1/admin/companies/{company_id}/status`: Safe company activation/deactivation preserving posting history and applications.
  - `GET /api/v1/admin/jobs`: Job directory with search, company search, status filtering, active filtering, and applicant counts.
  - `GET /api/v1/admin/jobs/{job_id}`: Enriched job details with applicant count.
  - `PATCH /api/v1/admin/jobs/{job_id}/{publish|unpublish|activate|deactivate}`: Authoritative job moderation preserving lifecycle validation.
  - `GET /api/v1/admin/internships`: Internship directory with search, company search, status filtering, active filtering, and applicant counts.
  - `GET /api/v1/admin/internships/{internship_id}`: Enriched internship details with applicant count.
  - `PATCH /api/v1/admin/internships/{internship_id}/{publish|unpublish|activate|deactivate}`: Authoritative internship moderation.
  - `GET /api/v1/admin/applications`: Global application monitoring across all postings and companies with candidate search, company search, status filter, type filter, and pagination.
  - `GET /api/v1/admin/applications/{application_id}`: Enriched application details with candidate profile, opportunity info, attached resume metadata, and full `status_history` audit timeline.
- **Frontend Architecture & Navigation**:
  - `frontend/src/services/adminService.js`: Centralized Axios client for all admin dashboard, user, company, job, internship, and application APIs.
  - `frontend/src/components/admin/AdminNav.jsx`: Reusable admin sub-navigation bar (Overview, Users, Companies, Jobs, Internships, Applications).
  - `frontend/src/pages/admin/AdminDashboardPage.jsx`: Real metrics overview, application pipeline status breakdown cards, and recent activity feeds.
  - `frontend/src/pages/admin/AdminUsersPage.jsx`: User search, role filter, status filter, pagination, user details modal, and account activation/deactivation confirmation dialog.
  - `frontend/src/pages/admin/AdminCompaniesPage.jsx`: Company search, status filter, pagination, company details modal with recruiters, and activation/deactivation dialog.
  - `frontend/src/pages/admin/AdminJobsPage.jsx`: Job search, company filter, status filter, active filter, pagination, details modal, and moderation actions (`publish`/`unpublish`, `activate`/`deactivate`).
  - `frontend/src/pages/admin/AdminInternshipsPage.jsx`: Internship search, company filter, status filter, active filter, pagination, details modal, and moderation actions.
  - `frontend/src/pages/admin/AdminApplicationsPage.jsx`: Platform-wide application monitoring, candidate search, status filter, type filter, company search, details modal with attached resume download, and `<ApplicationStatusTimeline>` audit history.
  - `Navbar.jsx`: Added "Admin" link for `ADMIN` role users and updated badge to `Phase 12`.
- **Automated Test Suite**:
  - **181 total tests passing** (100% pass rate) with 32 comprehensive tests in `backend/tests/test_admin.py` covering authorization, metrics aggregation, recent activity, user/company/job/internship/application management, and sensitive field omission.

### Phase 13 — AI-Powered Features: NLP Resume Analysis, Skill Matching & Recommendations
- **Phase 13 Goal**: Meaningful, production-grade, explainable AI functionality operating locally without paid external AI APIs or cloud dependencies. Enhances candidate discovery and employer fit through resume parsing, taxonomy-driven skill extraction, transparent quality scoring, deterministic 0–100 matching, skill gap analysis, and personalized opportunity recommendations.

```
                      +---------------------------------------+
                      |       Frontend AI Client Tier         |
                      |   /ai (AIAssistantPage) & AIMatchCard |
                      +-------------------+-------------------+
                                          |
                                    REST API (Axios)
                                          |
                                          v
                      +---------------------------------------+
                      |         Backend API Router            |
                      |        /api/v1/ai (ai.py)             |
                      +-------------------+-------------------+
                                          |
                                          v
                      +---------------------------------------+
                      |           AIService Layer             |
                      |          (ai_service.py)              |
                      +---+-----------+-----------+-------+---+
                          |           |           |       |
            +-------------+     +-----+-----+     |       +-------------+
            |                   |           |     |                     |
            v                   v           v     v                     v
   +-----------------+   +------------+   +-------------+   +--------------------+
   |  ResumeParser   |   |   Skill    |   |   Resume    |   |     JobMatcher     |
   | (pypdf/docx)    |   | Extractor  |   |  Analyzer   |   | (Weighted Scoring) |
   +-----------------+   +------------+   +-------------+   +---------+----------+
                                                                      |
                                                                      v
                                                            +--------------------+
                                                            | RecommendationEng. |
                                                            | (Ranking Pipeline) |
                                                            +--------------------+
```

- **NLP & Text Processing Architecture (`backend/app/ai/text_processor.py`)**:
  - `clean_text`: Strips control characters, normalizes Unicode whitespace, collapses redundant blank lines, and truncates text at a safe ceiling (`AI_MAX_TEXT_LENGTH = 50,000` chars).
  - `tokenize`: Word boundary tokenization lowercasing alphabetic and alphanumeric tokens.
  - `compute_text_similarity`: Uses `scikit-learn` `TfidfVectorizer` with english stop-words removal and sublinear term frequency scaling (`sublinear_tf=True`), computing cosine similarity between candidate resume/profile text and opportunity descriptions. Includes a deterministic pure-Python term-frequency fallback if vectorizer execution encounters edge cases.
- **Skill Extraction Engine (`backend/app/ai/skill_extractor.py`)**:
  - Extensible taxonomy categorized into:
    - **Programming**: Python, Java, JavaScript, TypeScript, C, C++, C#, Go, Rust, PHP, Ruby, Swift, Kotlin, Dart, R, Scala, etc.
    - **Backend**: FastAPI, Django, Flask, Node.js, Express, Spring Boot, Ruby on Rails, ASP.NET, NestJS, REST API, GraphQL, Microservices, gRPC, Celery.
    - **Frontend**: React, Angular, Vue, Next.js, Nuxt.js, Svelte, HTML, CSS, Tailwind CSS, Bootstrap, Redux, Sass/SCSS.
    - **Database**: PostgreSQL, MySQL, MongoDB, SQLite, Redis, Cassandra, Elasticsearch, DynamoDB, Oracle, SQL, NoSQL.
    - **AI / ML**: Machine Learning, Deep Learning, NLP, Computer Vision, TensorFlow, PyTorch, Scikit-learn, Pandas, NumPy, OpenCV, Keras, LLM, Generative AI.
    - **Cloud & DevOps**: AWS, Azure, GCP, Docker, Kubernetes, Git, GitHub, GitLab, CI/CD, Linux, Terraform, Ansible, Nginx.
  - **Alias Normalization**: Maps common abbreviations (`js` -> `JavaScript`, `ts` -> `TypeScript`, `postgres`/`postgresql` -> `PostgreSQL`, `reactjs` -> `React`, `node` -> `Node.js`, `sklearn` -> `Scikit-learn`, `k8s` -> `Kubernetes`, `py` -> `Python`, `gcp` -> `GCP`, `aws` -> `AWS`, `docker` -> `Docker`).
  - Regex Boundary Safety: Word boundary pattern matching with negative lookbehinds preventing `.js` in `Node.js` from false-positive triggering on standalone JavaScript.
- **Resume Parser (`backend/app/ai/resume_parser.py`)**:
  - Local, in-memory stream extraction for authenticated candidate files.
  - **PDF Extraction**: Uses `pypdf.PdfReader` with page iteration, empty-stream safeguards, and graceful error catching.
  - **DOCX Extraction**: Uses `docx.Document` inspecting paragraphs and document table cells.
  - Sanitization: Replaces null bytes (`\x00`), normalizes spaces, and bounds maximum processed characters.
  - Privacy: Does not log full resume text; storage paths remain strictly server-internal.
- **Resume Analyzer & Quality Scoring (`backend/app/ai/resume_analyzer.py`)**:
  - Deterministic 0–100 quality score composed of 6 weighted dimensions:
    1. **Skills Breadth & Depth** (max 25 pts): Based on detected technical skills count and category diversity.
    2. **Experience & Projects** (max 25 pts): Keyword signals for work history, projects, roles, and quantifiable outcomes.
    3. **Education Coverage** (max 15 pts): Recognition of degrees (`bachelor`, `master`, `phd`, `computer science`, `engineering`, `university`).
    4. **Contact & Professional Presentation** (max 15 pts): Presence of contact information (email, phone, linkedin, github, portfolio).
    5. **Action Verbs & Achievements** (max 10 pts): Detection of impact verbs (`developed`, `architected`, `led`, `optimized`, `reduced`, `increased`).
    6. **Content Substantiality** (max 10 pts): Word count and structural formatting checks.
  - **Inferred Experience Level**: Rules-based detection (`Entry-Level`, `Junior`, `Mid-Level`, `Senior`, `Lead / Principal`, or `Unknown`).
  - **Explainability**: Generates transparent lists of `strengths` and prioritized `improvement_areas` (e.g. adding quantifiable achievements, certifications, or broadening technical categories).
- **Explainable Opportunity Matcher (`backend/app/ai/job_matcher.py`)**:
  - Calculates deterministic match score (0–100%) between candidate profile/resume and a Job or Internship:
    - **Skill Alignment (50% weight)**: Jaccard overlap between candidate skills (extracted from resume + saved profile) and job requirements/skills.
    - **Content Relevance (25% weight)**: TF-IDF cosine similarity between candidate resume text/profile overview and job description/requirements.
    - **Experience Level Alignment (15% weight)**: Heuristic compatibility between candidate inferred/profile experience and required posting experience level.
    - **Profile Completeness (10% weight)**: Leverages candidate profile strength or resume completeness.
  - Return Payload:
    - `match_score`: Integer (0–100).
    - `matched_skills`: Normalized list of overlapping technical skills.
    - `missing_skills`: List of required skills not yet present in candidate resume/profile.
    - `matching_reasons`: Human-readable reasons explaining the positive alignment.
    - `improvement_suggestions`: Targeted recommendations for closing skill gaps.
- **Skill-Gap Analysis**:
  - Explicit comparison endpoint returning `current_skills`, `required_skills`, `matched_skills`, `missing_skills`, and suggested learning resources.
- **Recommendation Engine (`backend/app/ai/recommender.py`)**:
  - Ranks active, published job and internship opportunities using candidate match scores.
  - Excludes inactive, draft, or closed postings.
  - Limits evaluation to the top candidate pool (default 50) and returns sorted results by descending `match_score`.
- **API Endpoints (`/api/v1/ai`)**:
  - `POST /api/v1/ai/resumes/{resume_id}/analyze`: Analyzes authenticated candidate's resume (quality score, detected skills, category breakdown, strengths, improvements).
  - `GET /api/v1/ai/match/jobs/{job_id}`: Calculates explainable match between candidate and job posting (accepts optional `resume_id`).
  - `GET /api/v1/ai/match/internships/{internship_id}`: Calculates explainable match between candidate and internship posting.
  - `GET /api/v1/ai/skill-gap/jobs/{job_id}`: Computes skill gap analysis for a job.
  - `GET /api/v1/ai/skill-gap/internships/{internship_id}`: Computes skill gap analysis for an internship.
  - `GET /api/v1/ai/recommendations/jobs`: Returns top personalized job recommendations for candidate.
  - `GET /api/v1/ai/recommendations/internships`: Returns top personalized internship recommendations for candidate.
- **Security & RBAC Enforcement**:
  - All AI endpoints require authenticated JWT tokens (`require_jobseeker_or_admin`).
  - Strict Resume Ownership: Candidate A cannot analyze or match using Candidate B's resume (`HTTP 403 Forbidden`).
  - Recruiter Access Isolation: Recruiters cannot invoke private candidate resume analysis arbitrarily (`HTTP 403 Forbidden`).
  - Privacy: Extracted resume text is processed in-memory and never logged or exposed in API errors.
  - Technology Transparency: System uses explainable Python NLP, TF-IDF vectorization, cosine similarity, and taxonomy matching; it does not claim generative LLM capabilities.
- **Frontend Architecture**:
  - `frontend/src/services/aiService.js`: Centralized Axios client for all AI analysis, matching, skill gaps, and recommendations.
  - `frontend/src/components/ai/AIMatchCard.jsx`: Interactive, responsive card displaying circular match progress, matched/missing skill badges, explanation bullet points, improvement suggestions, and resume switcher dropdown.
  - `frontend/src/pages/AIAssistantPage.jsx`: Candidate AI Career Assistant dashboard featuring resume selector, analysis trigger, circular score gauge, score breakdown bars, categorized skill tags, strengths/areas for improvement, and ranked job & internship recommendation feeds.
  - Embedded in `JobDetailsPage.jsx` and `InternshipDetailsPage.jsx`: Placed directly above posting details for instant candidate feedback.
  - `Navbar.jsx`: Added "AI Assistant" link for `JOB_SEEKER` users and upgraded badge to `Phase 13`.
- **Automated Test Suite**:
  - **220 total tests passing** (100% pass rate) with 39 new tests in `backend/tests/test_ai.py` verifying text preprocessing, skill extraction, PDF/DOCX parsing, resume analysis, quality scoring, explainable matching, skill-gap analysis, recommendations, and security authorization.

---

## 14. Phase 14 Notifications & Email System Architecture

### 14.1 System Overview & Event Pipeline
Phase 14 implements a unified notification and email alert system. All notifications are driven through an event-based architecture that checks user preferences prior to persistence and dispatches emails asynchronously.

```
       [Application / Posting / Admin Event]
                         |
                         v
              +---------------------+
              | NotificationService |
              +----------+----------+
                         |
     +-------------------+-------------------+
     |                                       |
     | [Check Preferences]                   | [Check Email Preferences]
     v                                       v
+------------------------+          +-------------------------+
| In-App Notification DB |          | Async BackgroundTasks   |
| (PostgreSQL Database)  |          | EmailService Dispatch   |
+------------------------+          +------------+------------+
                                                 |
                                     +-----------+-----------+
                                     |                       |
                                     v                       v
                              [Dev / Test Mode]       [SMTP Delivery]
                              (In-Memory Log)         (Secure TLS)
```

### 14.2 Database Models & Alembic Migration
- **Revision**: `f3c5d7e9b1a2_add_notifications_module.py` (chained directly from `b4d6f8a0c2e3`).
- **`Notification` Model (`backend/app/models/notification.py`)**:
  - `id`: Integer primary key.
  - `user_id`: Foreign key to `users.id` with `ondelete="CASCADE"`.
  - `notification_type`: String matching `NotificationType` enum (`APPLICATION_SUBMITTED`, `NEW_APPLICATION_RECEIVED`, `APPLICATION_STATUS_CHANGED`, `APPLICATION_WITHDRAWN`, `JOB_PUBLISHED`, `JOB_CLOSED`, `INTERNSHIP_PUBLISHED`, `INTERNSHIP_CLOSED`, `SYSTEM`, `SECURITY`).
  - `title`: String (255 chars).
  - `message`: Text content.
  - `related_entity_type`: Optional string (`APPLICATION`, `JOB`, `INTERNSHIP`, `COMPANY`, `SECURITY`).
  - `related_entity_id`: Optional integer ID of the associated entity.
  - `is_read`: Boolean with default `False`.
  - `read_at`: Nullable timezone-aware datetime.
  - `created_at`: Timezone-aware datetime default `func.now()`.
  - **Indexes**:
    - `ix_notifications_user_id`, `ix_notifications_notification_type`, `ix_notifications_is_read`, `ix_notifications_created_at`.
    - Composite indexes: `ix_notifications_user_is_read` (`user_id`, `is_read`) and `ix_notifications_user_created_at` (`user_id`, `created_at desc`).
- **`NotificationPreference` Model (`backend/app/models/notification_preference.py`)**:
  - `id`: Integer primary key.
  - `user_id`: Foreign key to `users.id` with `ondelete="CASCADE"`, unique.
  - In-app channels: `in_app_application_updates` (default True), `in_app_recommendations` (True), `in_app_recruiter_activity` (True), `in_app_system` (True).
  - Email channels: `email_application_updates` (default True), `email_recommendations` (False), `email_recruiter_activity` (True), `email_system` (True).
  - `updated_at`: Nullable timezone-aware datetime.
  - **Security Invariance**: Critical alerts (`NotificationType.SECURITY`) bypass preference suppression and are guaranteed to deliver.

### 14.3 Notification & Email Services
- **`NotificationService` (`backend/app/services/notification_service.py`)**:
  - `get_or_create_preferences(db, user_id)`: Fetches or lazily instantiates default preferences.
  - `should_deliver_in_app(db, user_id, notification_type)`: Evaluates user toggle for category.
  - `should_deliver_email(db, user_id, notification_type)`: Evaluates email toggle for category.
  - `create_notification(db, user_id, notification_type, title, message, ...)`: Creates in-app record if permitted or forced by security policy.
  - `get_notifications(...)`: Paginated retrieval with newest-first ordering, `unread_only` filter, and `type` filter.
  - `get_unread_count(db, user_id)`: Fast indexed scalar query.
  - `mark_as_read(db, notification_id, user_id)`: Safe idempotent single-item read update.
  - `mark_all_read(db, user_id)`: Batch update for all unread items belonging to the user.
- **`EmailService` (`backend/app/services/email_service.py`)**:
  - Configurable through environment: `EMAIL_ENABLED`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM`, `SMTP_USE_TLS`.
  - Development / Test Mode: When `EMAIL_ENABLED=false`, simulates delivery safely into an in-memory `sent_emails_log` without opening network connections.
  - Template Engine: Renders structured HTML & plain-text templates for `application_submitted`, `new_application_received`, `application_status_changed`, `application_withdrawn`, and `security_alert`.
  - Non-blocking execution: Invoked through FastAPI `BackgroundTasks`, isolating response latency and shielding in-app notification persistence from SMTP errors.
  - Security & Privacy: Never logs SMTP credentials, authorization tokens, or sensitive message content.

### 14.4 REST API Surface (`/api/v1/`)
- `GET /api/v1/notifications`: List paginated notifications with optional `unread_only` and `type` filtering.
- `GET /api/v1/notifications/unread-count`: Returns integer `{ "unread_count": N }`.
- `GET /api/v1/notifications/{id}`: Retrieves single notification verifying user ownership.
- `PATCH /api/v1/notifications/{id}/read`: Marks single notification as read.
- `POST /api/v1/notifications/mark-all-read`: Marks all notifications for user as read.
- `GET /api/v1/notification-preferences`: Retrieves user preference settings.
- `PUT /api/v1/notification-preferences`: Updates user preference settings with partial fields.

### 14.5 Frontend Integration & Security
- **`NotificationBell.jsx`**:
  - Bell trigger in navbar with unread badge counter.
  - Auto-polls every 30 seconds for real-time responsiveness.
  - Dropdown popover displaying recent notifications, quick read action, and direct entity routing.
- **`NotificationsPage.jsx` (`/notifications`)**:
  - Full-page center with category tabs (`All`, `Unread`, `Applications`, `Postings`, `Security & System`).
  - Read/unread visual distinction, mark as read toggle, batch "Mark all read" button.
  - Responsive pagination.
- **`NotificationPreferencesPage.jsx` (`/settings/notifications`)**:
  - Dual in-app and email toggle switches for each category.
  - Explanatory security policy banner highlighting protected alerts.
- **Navigation Security**:
  - Notification entities reference strictly internal identifiers (`related_entity_type` + `related_entity_id`).
  - No arbitrary redirect URLs are stored or accepted, preventing open-redirect attacks.
  - Target routes enforce their native role-based and ownership checks upon navigation.

### 14.6 Test Suite Validation
- **Phase 14 Test Suite (`backend/tests/test_notifications.py`)**: **34 comprehensive tests** (100% pass rate).
- **Full Backend Regression**: **254 total tests passing** with 0 failures across all 14 phases.

---

## 15. Phase 15: Security Hardening & Abuse Prevention Architecture

### 15.1 Defense-in-Depth Security Layers
1. **Cryptographic Identity Verification**:
   - `Argon2id` password hashing algorithm (`argon2-cffi`) with secure memory-hard and time-cost parameters.
   - `HS256` signed JWT access tokens with short-lived expiration windows (default 60 minutes) and strict audience/issuer bounds.
2. **Volumetric Abuse & Rate Limiting**:
   - Sliding-window in-process rate limiter (`backend/app/core/rate_limiter.py`) protecting critical entrypoints:
     - Authentication (`/login`: 15/min, `/register`: 10/min)
     - File Uploads (`/resumes/upload`: 20/min)
     - Heavy NLP Computations (`/ai/*`: 30/min)
3. **HTTP Defense-in-Depth Middleware**:
   - Custom `SecurityHeadersMiddleware` enforcing:
     - `X-Content-Type-Options: nosniff` (mitigating MIME-sniffing attacks)
     - `X-Frame-Options: DENY` (preventing clickjacking)
     - `Strict-Transport-Security` (forcing HTTPS transport)
     - `Content-Security-Policy` and `Referrer-Policy: strict-origin-when-cross-origin`
4. **File Upload Security & Magic Byte Inspection**:
   - Resumes verified via file signature / magic bytes (`%PDF-` for PDF, `PK\x03\x04` for DOCX) rather than untrusted client-supplied MIME headers.
   - Strict 5MB file ceiling and null-byte filename path traversal defenses.
   - Stored with randomly generated UUID filenames in private, sandboxed filesystem storage.
5. **Authorization & RBAC Enforcement**:
   - Declarative role hierarchy (`JOB_SEEKER`, `RECRUITER`, `ADMIN`).
   - Strict object ownership guards preventing IDOR (Insecure Direct Object Reference) vulnerabilities on resumes, profiles, and applications.

---

## 16. Phase 16: Production Deployment Architecture & System Lifecycle

### 16.1 High-Level System Architecture
```mermaid
graph TD
    Client["React 19 SPA (Vite + Tailwind)"] -->|HTTPS / REST| Gate["FastAPI Gateway (Uvicorn)"]
    Gate --> MidSec["Security Headers & CORS Middleware"]
    MidSec --> RL["Sliding-Window Rate Limiter"]
    RL --> Router["API Router (/api/v1)"]
    
    Router --> AuthSvc["Auth & Security (Argon2id + JWT)"]
    Router --> PostSvc["Jobs & Internships Service"]
    Router --> AppSvc["Application Lifecycle Engine"]
    Router --> ResumeSvc["Resume Validation & Parser"]
    Router --> AISvc["AI Matching & Skill Gap (scikit-learn)"]
    Router --> NotifSvc["Notification & SMTP Email Service"]
    
    AuthSvc --> DB[(PostgreSQL 14+)]
    PostSvc --> DB
    AppSvc --> DB
    ResumeSvc --> Storage[("Sandboxed Resume Storage")]
    ResumeSvc --> DB
    AISvc --> DB
    NotifSvc --> DB
    NotifSvc --> SMTP["External SMTP Server"]
```

### 16.2 Authentication & Token Verification Flow
```mermaid
sequenceDiagram
    autonumber
    actor User as Client (Browser)
    participant API as FastAPI Auth Router
    participant Sec as Security Service
    participant DB as PostgreSQL Database

    User->>API: POST /api/v1/auth/login (email, password)
    API->>DB: Query User by email
    DB-->>API: Return User entity & Argon2id hash
    API->>Sec: Verify password against Argon2id hash
    alt Invalid Credentials
        Sec-->>API: Verification Failed
        API-->>User: 401 Unauthorized ("Invalid credentials")
    else Valid Credentials
        Sec-->>API: Password Verified
        API->>Sec: Generate JWT Access Token (HS256, exp: 60m)
        Sec-->>API: Signed JWT Token
        API-->>User: 200 OK {access_token, token_type: "bearer", user}
    end

    User->>API: Subsequent Request + Header Authorization: Bearer <token>
    API->>Sec: Decode & validate JWT claims
    Sec-->>API: Extracted user_id & role
    API->>API: Enforce Role-Based Access Control (RBAC)
    API-->>User: 200 OK (Protected Resource)
```

### 16.3 Application Lifecycle & State Transitions
```mermaid
stateDiagram-v2
    [*] --> APPLIED : Candidate Submits Application
    APPLIED --> UNDER_REVIEW : Recruiter Opens & Reviews Resume
    APPLIED --> WITHDRAWN : Candidate Withdraws
    UNDER_REVIEW --> INTERVIEWING : Recruiter Schedules Interview
    UNDER_REVIEW --> REJECTED : Not Selected
    UNDER_REVIEW --> WITHDRAWN : Candidate Withdraws
    INTERVIEWING --> OFFERED : Candidate Selected
    INTERVIEWING --> REJECTED : Not Selected
    INTERVIEWING --> WITHDRAWN : Candidate Withdraws
    OFFERED --> [*] : Candidate Accepts / Hired
    REJECTED --> [*] : Candidate Notified
    WITHDRAWN --> [*] : Application Closed
```

### 16.4 AI Explainable Resume Matching Flow
```mermaid
flowchart TD
    A["Raw Resume Text (Extracted PDF/DOCX)"] --> B["Deterministic Tokenization & Normalization"]
    C["Job Description & Requirements"] --> D["Deterministic Tokenization & Normalization"]
    
    B --> E["TF-IDF Vectorizer"]
    D --> E
    
    E --> F["Compute Cosine Similarity (scikit-learn)"]
    B --> G["Extract Candidate Skills"]
    D --> H["Extract Required Job Skills"]
    
    G --> I["Skill-Gap Analysis"]
    H --> I
    
    F --> J["Weighted Match Formulation"]
    I --> J
    
    J --> K["Structured Explainable Report"]
    K --> L["Match Percentage (e.g. 84%)"]
    K --> M["Matched Technical Skills"]
    K --> N["Missing Skill Recommendations"]
```

### 16.5 Production Deployment Topology
```mermaid
graph LR
    subgraph Edge["Client Delivery (Vercel Edge Network)"]
        SPA["React 19 Static Bundle (dist/)"]
        Rewrite["vercel.json SPA Rewrites"]
    end

    subgraph Cloud["Backend Compute (Render / Railway)"]
        Uvicorn["Uvicorn ASGI Server (0.0.0.0:$PORT)"]
        FastAPI["FastAPI Web Application"]
        Alembic["Alembic Auto-Migration on Build"]
        LocalStorage["Sandboxed Local Resume Volume"]
    end

    subgraph ManagedData["Managed Database Tier (PostgreSQL)"]
        Postgres[(Managed PostgreSQL 14+ with SSL)]
    end

    SPA -->|HTTPS REST API Requests| Uvicorn
    Uvicorn --> FastAPI
    FastAPI -->|psycopg2 pool_pre_ping| Postgres
    FastAPI --> LocalStorage
    Alembic -->|Linear Schema Upgrades| Postgres
```

### 16.6 Production Fail-Safe Configuration
- **Pydantic Model Validator**: Fails safely during startup if `ENVIRONMENT=production` and `SECRET_KEY` is unchanged, `DATABASE_URL` targets localhost or SQLite, or `ALLOWED_ORIGINS` is wildcarded.
- **Health Probes**:
  - `/api/health`: Safe liveness probe reporting service status and version without leaking internal paths or secrets.
  - `/api/ready`: Readiness probe verifying live database connectivity (`SELECT 1`) returning HTTP 200 when ready and HTTP 503 when dependencies are unreachable.


