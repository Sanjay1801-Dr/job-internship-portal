# Project Structure & Architecture Guide

This document outlines the directory structure and responsibilities of each module within the **Full-Stack Job & Internship Portal (CareerPulse)**.

---

## High-Level Repository Layout

```
job-portal/
├── backend/                  # FastAPI REST API Backend
│   ├── alembic/              # Database migration version control
│   │   ├── versions/         # Linear revision scripts
│   │   └── env.py            # Migration runtime environment
│   ├── app/                  # Application source code
│   │   ├── api/              # API endpoints and route definitions
│   │   ├── core/             # Configuration, security, rate limiting & middleware
│   │   ├── database/         # SQLAlchemy engine, session factory & base metadata
│   │   ├── models/           # SQLAlchemy 2.0 ORM database entities
│   │   ├── schemas/          # Pydantic v2 data validation & serialization schemas
│   │   ├── services/         # Business logic, ML algorithms & data operations
│   │   └── main.py           # Application entrypoint & middleware assembly
│   ├── scripts/              # Operational & seeding utilities
│   │   └── seed_demo.py      # Development-only synthetic dataset generator
│   ├── storage/              # Local private resume repository (gitignored)
│   ├── tests/                # Automated pytest test suites
│   ├── alembic.ini           # Alembic database configuration
│   ├── requirements.txt      # Pinned production Python dependencies
│   └── .env.example          # Backend environment variable template
│
├── frontend/                 # React Single Page Application (SPA)
│   ├── src/
│   │   ├── components/       # Reusable UI component modules
│   │   │   ├── admin/        # Admin portal tables, modals & action bars
│   │   │   ├── ai/           # AI match score cards, skill gap visualizers
│   │   │   ├── auth/         # Role-based protected route wrappers
│   │   │   ├── common/       # Badges, loaders, buttons, dialogs
│   │   │   ├── postings/     # Job and internship form controls
│   │   │   ├── profile/      # Experience, skill tag & education editors
│   │   │   ├── resumes/      # Secure upload dropzones & metadata views
│   │   │   └── search/       # Multi-facet search and filter components
│   │   ├── context/          # React context providers (AuthContext)
│   │   ├── pages/            # Routable top-level page views
│   │   │   ├── admin/        # System governance & platform audit views
│   │   │   ├── AIAssistantPage.jsx
│   │   │   ├── ApplicationsPage.jsx
│   │   │   ├── CompanyManagementPage.jsx
│   │   │   ├── HomePage.jsx
│   │   │   ├── InternshipsPage.jsx
│   │   │   ├── JobsPage.jsx
│   │   │   ├── LoginPage.jsx
│   │   │   ├── NotificationsPage.jsx
│   │   │   ├── ProfilePage.jsx
│   │   │   └── RegisterPage.jsx
│   │   ├── services/         # Axios HTTP client wrappers per domain
│   │   ├── App.jsx           # Client router hierarchy & layout orchestration
│   │   ├── main.jsx          # React DOM root bootstrapping
│   │   └── index.css         # Tailwind CSS & global design system tokens
│   ├── package.json          # Node dependencies and build scripts
│   ├── vite.config.js        # Vite build tool configuration
│   ├── vercel.json           # Vercel SPA routing rewrite rules & headers
│   └── .env.example          # Frontend environment template
│
├── docs/                     # Comprehensive engineering documentation
│   ├── api.md                # Complete API endpoint inventory
│   ├── architecture.md       # High-level architecture and Mermaid system diagrams
│   ├── deployment.md         # Step-by-step production deployment manual
│   ├── demo-guide.md         # 5–10 minute presentation walkthrough script
│   ├── project-structure.md  # Detailed codebase layout & module map (this document)
│   ├── security-audit.md     # Phase 15 security audit & hardening report
│   └── testing.md            # Test strategies, commands & verification checklist
│
├── render.yaml               # Render Blueprint infrastructure definition
├── .env.example              # Root multi-service environment template
└── .gitignore                # Production repository hygiene exclusions
```

---

## Backend Architecture & Responsibilities

### 1. `backend/app/core/`
- **`config.py`**: Pydantic `BaseSettings` object managing environment configurations (`ENVIRONMENT`, `DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`, etc.). Enforces fail-safe validation preventing insecure development defaults from running in production.
- **`security.py`**: Cryptographic routines powered by `Argon2id` password hashing (`argon2-cffi`) and standard JWT token encoding/decoding (`pyjwt`).
- **`security_headers.py`**: Custom ASGI middleware enforcing defense-in-depth HTTP response headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Strict-Transport-Security`, `Content-Security-Policy`, `Referrer-Policy`).
- **`rate_limiter.py`**: In-process sliding-window rate limiter defending authentication, file upload, and computational AI endpoints from volumetric abuse.

### 2. `backend/app/database/`
- **`base.py`**: Declarative base metadata class for SQLAlchemy ORM models.
- **`session.py`**: Connection engine initialization with connection pooling (`pool_pre_ping=True`) and dialect normalization (`postgres://` to `postgresql+psycopg2://`). Provides the `get_db()` dependency generator.
- **`init_db.py`**: Schema inspection and administrative initializations.

### 3. `backend/app/models/`
- **`user.py`**: Account identity supporting three distinct roles: `JOB_SEEKER`, `RECRUITER`, and `ADMIN`.
- **`company.py`**: Organization profile, industry classification, branding, and verification status.
- **`job.py`**: Job vacancies with structured salary ranges, employment types, and required skill sets.
- **`internship.py`**: Student and early-career listings with stipends, duration, and deadlines.
- **`profile.py`**: Candidate career history, education records, portfolios, and categorized skills.
- **`resume.py`**: Private resume storage metadata (UUID filename, original name, SHA-256 hash, MIME type).
- **`application.py`**: Job and internship application lifecycles with state transition history.
- **`notification.py`**: In-app user notifications linked to platform events.
- **`notification_preference.py`**: Granular notification delivery preferences per user.

### 4. `backend/app/services/`
- **`ai_service.py`**: Explainable, deterministic NLP engine leveraging TF-IDF vectorization and cosine similarity (`scikit-learn`) for resume analysis, job matching, and skill gap discovery.
- **`resume_service.py`**: File validation (magic number verification, size caps, path traversal defense) and PDF/DOCX text extraction (`pypdf`, `python-docx`).
- **`email_service.py`**: Transactional SMTP email delivery engine with HTML templates and safe delivery logging.
- **`notification_service.py`**: Dispatches in-app notifications and queues email triggers on critical state events.
- **`application_service.py`**: Manages candidate submissions, recruiter status progressions, and notes.

### 5. `backend/app/api/`
- **`v1/`**: Versioned API endpoints partitioned by resource domain (`auth`, `users`, `profile`, `companies`, `jobs`, `internships`, `applications`, `resumes`, `admin`, `ai`, `notifications`, `health`).
- **`router.py`**: Unifies versioned routes under `/api/v1` while preserving backward-compatible health check probes at `/api/health` and `/api/ready`.

---

## Frontend Architecture & Responsibilities

### 1. `frontend/src/components/`
- **Modular Isolation**: UI elements are divided into domain-specific subfolders (`postings`, `resumes`, `search`, `admin`, `ai`) to promote reusability and maintainability.
- **State Feedback**: Components implement clear loading skeletons, empty states, and error alerts.
- **Design Tokens**: Structured Tailwind CSS utilities paired with modern glassmorphism panels, harmonious palettes, and responsive layouts.

### 2. `frontend/src/context/`
- **`AuthContext.jsx`**: Centralized authentication state manager. Handles JWT persistence in `localStorage`, user role decoding, and automatic token expiry cleanup.

### 3. `frontend/src/services/`
- **`api.js`**: Centralized Axios client configured with automatic JWT header injection (`Authorization: Bearer <token>`) and 401 interception.
- **Domain Services**: Thin HTTP abstractions (`jobService.js`, `aiService.js`, etc.) isolating component code from backend endpoint URLs.

---

## Environment Separation & Boundaries

| Component | Local Development | Production Target |
| :--- | :--- | :--- |
| **API Server** | Uvicorn with auto-reload (`127.0.0.1:8000`) | Uvicorn standard without reload on Render/Railway (`0.0.0.0:$PORT`) |
| **Frontend** | Vite Dev Server with HMR (`localhost:5173`) | Vercel static edge network with SPA rewrites (`*.vercel.app`) |
| **Database** | PostgreSQL (or SQLite in automated test fixtures) | Managed PostgreSQL (Supabase / Neon / Render) |
| **File Storage** | Local sandboxed filesystem (`storage/resumes/`) | Private server volume (or cloud bucket in future milestones) |
| **Rate Limiter** | In-process memory store | In-process memory store (single instance) |
