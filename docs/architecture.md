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
    JOENS ||--o{ APPLICATIONS : receives
    JOBS ||--o{ SAVED_JOBS : bookmarked_in
    INTERNSHIPS ||--o{ APPLICATIONS : receives
    RESUMES ||--o{ APPLICATIONS : attached_to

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


