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
│   │   │   ├── company.py
│   │   │   ├── job.py
│   │   │   ├── internship.py
│   │   │   ├── application.py
│   │   │   ├── resume.py
│   │   │   └── saved_job.py
│   │   ├── schemas/      # Pydantic v2 validation DTOs
│   │   │   ├── auth.py   # Registration, login, token schemas
│   │   │   ├── user.py
│   │   │   ├── company.py
│   │   │   ├── job.py
│   │   │   ├── internship.py
│   │   │   ├── application.py
│   │   │   ├── resume.py
│   │   │   └── saved_job.py
│   │   ├── services/     # Business logic layer
│   │   │   ├── auth_service.py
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

## 4. Current Phase: Phase 4
- **Phase 4 Goal**: Authentication & Authorization.
- Secure password hashing using modern **Argon2id** (`argon2-cffi`).
- Asymmetric/symmetric JSON Web Tokens (**JWT**) with `sub`, `role`, `email`, `iat`, and `exp` claims.
- Production authentication endpoints under `/api/v1/auth/`:
  - `POST /register`: Registers `JOB_SEEKER` or `RECRUITER` with company affiliation validation and rejection of `ADMIN` self-registration.
  - `POST /login`: Credential verification against Argon2 hashes, emitting standard Bearer tokens.
  - `GET /me`: Returns authenticated profile, guaranteeing zero leakage of `password_hash`.
  - `POST /refresh`: Safe token renewal mechanism.
  - `POST /logout`: Stateless token invalidation instruction.
- Role-based authorization (`JOB_SEEKER`, `RECRUITER`, `ADMIN`):
  - Recruiter company resource authorization (recruiters cannot create, modify, or delete another company's jobs/internships).
  - Admin-only routes for user directory listing and administrative user creation.
- Frontend Auth Foundation:
  - `authService.js`: API methods, token persistence, profile caching in `localStorage`.
  - `AuthContext.jsx`: Global authentication provider and `useAuth` hook.
  - Axios request/response interceptor injecting Bearer tokens and gracefully handling 401s without infinite redirect loops.
- 47 automated tests passing with 100% test success rate.

