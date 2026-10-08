# Full-Stack Job & Internship Portal (CareerPulse)

[![Phase](https://img.shields.io/badge/Phase-16%20Production%20Ready-emerald.svg)](https://github.com/)
[![Frontend](https://img.shields.io/badge/Frontend-React%2019%20%7C%20Vite%208%20%7C%20TailwindCSS-61DAFB.svg)](https://react.dev/)
[![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20SQLAlchemy%202.0%20%7C%20Pydantic%20v2-009688.svg)](https://fastapi.tiangolo.com/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL%2014+-336791.svg)](https://www.postgresql.org/)
[![Tests](https://img.shields.io/badge/Tests-305%20Passing-success.svg)](docs/testing.md)
[![Security](https://img.shields.io/badge/Security-Argon2id%20%7C%20Rate%20Limited%20%7C%20Headers-indigo.svg)](docs/security-audit.md)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A production-grade, full-stack recruitment platform engineered to connect job seekers and students with employers through transparent postings, lifecycle application tracking, and explainable, zero-cost AI resume intelligence.

---

## 📌 Project Overview

Traditional hiring platforms often suffer from high operational bloat, opaque candidate filtering, and brittle integrations. **CareerPulse** solves this by delivering an end-to-end, high-performance web platform featuring:

1. **Candidates & Students**: Transparent compensation, structured portfolios, magic-byte validated resume uploads, and real-time application status tracking.
2. **Employers & Recruiters**: Verified company profiles, full-lifecycle vacancy management, stage-based applicant pipelines, and internal evaluation notes.
3. **Platform Administrators**: Centralized governance, moderation queues, verified company badges, and platform telemetry.
4. **Explainable AI Intelligence**: Deterministic NLP scoring powered by `scikit-learn` and TF-IDF cosine similarity, providing reproducible match scores and skill-gap recommendations without expensive third-party LLM API dependencies.

---

## ⚙️ Key Platform Features

- **Authentication & RBAC**: Stateless JSON Web Tokens (JWT) with memory-hard `Argon2id` password hashing. Strict role-based authorization across `JOB_SEEKER`, `RECRUITER`, and `ADMIN`.
- **Candidate Profiles**: Comprehensive career histories with structured work experiences, education records, verified portfolios, and interactive skill chips.
- **Recruiter & Company Profiles**: Corporate profile management with industry categorization, company size classification, and verification badges.
- **Postings Management**: Rich job openings (salary ranges, employment types, required skills) and dedicated internship cohorts (stipends, duration, application deadlines).
- **Multi-Faceted Search & Filtering**: Real-time debounced queries, location filtering, employment type toggles, and compensation range filtering.
- **Lifecycle Application Tracking**: End-to-end status progression (`APPLIED` → `UNDER_REVIEW` → `INTERVIEWING` → `OFFERED` / `REJECTED` / `WITHDRAWN`) with an immutable chronological audit trail.
- **Secure Resume Repository**: Magic-byte verified file uploads (`%PDF-` and `PK\x03\x04`), 5MB upload caps, randomized UUID filenames, and private server-side storage preventing unauthorized public exposure.
- **Dual Notification Engine**:
  - **In-App Notification Feed**: Real-time polling with an unread badge counter, category filters, and quick read states.
  - **Transactional SMTP Emails**: Asynchronous background email delivery for application milestones and security alerts with custom delivery preferences.
- **Administrative Governance**: Platform overview metrics, user account moderation, employer verification queues, and listing suspensions.
- **Abuse Prevention & Security Hardening**: In-process sliding-window rate limiting on critical endpoints, defense-in-depth security headers (`nosniff`, `DENY`, `HSTS`, `CSP`), and strict IDOR access guards.

---

## 🧠 Explainable AI & NLP Architecture

CareerPulse incorporates a **deterministic, local Python NLP/ML engine** rather than a generative LLM. This architectural decision guarantees zero external API billing, sub-millisecond execution, complete data privacy, and mathematically reproducible results.

```
┌────────────────────────────────┐         ┌────────────────────────────────┐
│   Parsed Resume Document       │         │   Job Opening Description      │
│  (Extracted Text via pypdf)    │         │  (Extracted Skills & Summary)  │
└───────────────┬────────────────┘         └───────────────┬────────────────┘
                │                                          │
                ▼                                          ▼
   [Tokenization & Normalization]             [Tokenization & Normalization]
                │                                          │
                └───────────────────┬──────────────────────┘
                                    │
                                    ▼
                      [TF-IDF Feature Vectorizer]
                                    │
                                    ▼
                  [Cosine Similarity Matrix Calculation]
                                    │
                                    ▼
       ┌────────────────────────────────────────────────────────┐
       │             Structured Explainable Output              │
       │  • Relevancy Percentage Score (0% – 100%)              │
       │  • Candidate Skills Identified                         │
       │  • Critical Skill Gaps & Actionable Recommendations   │
       │  • Resume Quality Audit (formatting, length, density)   │
       └────────────────────────────────────────────────────────┘
```

- **Document Parsing**: Native text extraction from PDF (`pypdf`) and Word (`python-docx`) files.
- **Skill Extraction & Normalization**: Dictionary-backed NLP taxonomy matching aliases to canonical technical skills.
- **TF-IDF & Cosine Similarity**: High-dimensional vector projection evaluating term frequency and inverse document relevance.
- **Skill-Gap Discovery**: Set-theoretic difference analysis presenting candidates with clear missing competencies.
- **Resume Quality Scoring**: Algorithmic assessment evaluating content density, section organization, and length thresholds.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend API** | Python 3.12, FastAPI, Uvicorn, Pydantic v2, Pydantic Settings |
| **ORM & Data Layer** | SQLAlchemy 2.0, Alembic (Linear Migrations), psycopg2-binary |
| **Database** | PostgreSQL 14+ (Production) \| SQLite in-memory (Automated Tests) |
| **AI / Machine Learning**| scikit-learn, NumPy, TF-IDF Vectorization, Cosine Similarity |
| **Frontend SPA** | React 19, Vite 8, Tailwind CSS, React Router DOM 7, Axios |
| **Icons & UI** | Lucide React, Custom Glassmorphism CSS Design Tokens |
| **Security & Crypto** | Argon2id (`argon2-cffi`), PyJWT, Custom Security Headers Middleware |
| **Automated QA** | pytest (305 passed), oxlint (0 errors), Vite Build (PASS) |

---

## 📐 System Architecture

CareerPulse implements a strictly decoupled, layered architecture:

```
[ Client Layer ]  React 19 SPA (Vite + Tailwind CSS)
       │
       ▼ (HTTPS REST / JSON / JWT)
[ Gateway Layer ] FastAPI Application + Security Headers + Rate Limiting
       │
       ▼ (Dependency Injection / Authorization)
[ Service Layer ] Auth │ Postings │ Applications │ Resumes │ AI NLP │ Notifications
       │
       ├─────────────────────────┬─────────────────────────┐
       ▼                         ▼                         ▼
[ Data Layer ]            [ AI Engine ]            [ Storage Layer ]
PostgreSQL 14+            scikit-learn TF-IDF      Sandboxed Local Filesystem
(Alembic Migrations)      Cosine Similarity        (UUID Masked Resumes)
```

For complete diagrams, authentication flows, and lifecycle state machines, see [docs/architecture.md](docs/architecture.md).

---

## 📂 Project Structure

```
job-portal/
├── backend/                  # FastAPI Application
│   ├── alembic/              # Linear database migration versions
│   ├── app/
│   │   ├── api/v1/           # Versioned REST route controllers
│   │   ├── core/             # Settings, Argon2id security, rate limiting
│   │   ├── database/         # Session factory, connection pool, base model
│   │   ├── models/           # SQLAlchemy 2.0 ORM database entities
│   │   ├── schemas/          # Pydantic v2 request & response contracts
│   │   └── services/         # Domain business logic & AI ML engine
│   ├── scripts/              # Safe synthetic demo seeding utilities
│   ├── storage/              # Private uploaded resumes (gitignored)
│   ├── tests/                # 305 automated test suites
│   ├── requirements.txt      # Pinned production Python dependencies
│   └── .env.example          # Backend environment template
├── frontend/                 # React 19 Single Page Application
│   ├── src/
│   │   ├── components/       # Domain-partitioned UI modules
│   │   ├── context/          # React AuthContext provider
│   │   ├── pages/            # Top-level view routes
│   │   └── services/         # Axios API clients
│   ├── vercel.json           # Vercel SPA rewrites & security headers
│   └── .env.example          # Frontend environment template
├── docs/                     # Comprehensive engineering manuals
│   ├── api.md                # Complete API endpoint catalog
│   ├── architecture.md       # Architectural deep-dive & Mermaid diagrams
│   ├── deployment.md         # Production cloud deployment guide
│   ├── demo-guide.md         # 5–10 minute presentation walkthrough
│   ├── project-structure.md  # Detailed codebase layout
│   └── testing.md            # Test strategies & smoke test checklist
├── render.yaml               # Render Blueprint infrastructure definition
└── README.md
```

---

## 💻 Local Setup & Installation

### Prerequisites
- Python 3.11+
- Node.js 18+ & npm
- PostgreSQL 14+ (or use default configuration for SQLite testing)

### 1. Backend Setup (Windows PowerShell)
```powershell
cd backend

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env

# Apply database migrations
alembic upgrade head

# Start development API server (127.0.0.1:8000)
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend Setup
```powershell
cd frontend

# Install Node modules
npm install

# Configure environment variables
copy .env.example .env

# Start Vite development server (localhost:5173)
npm run dev
```

### 3. (Optional) Seed Synthetic Demo Data
To populate the database with mock accounts, companies, job postings, and applications for presentation walkthroughs:
```powershell
cd backend
.venv\Scripts\python scripts\seed_demo.py
```
*Demo credentials: `demo.candidate@careerpulse.local` / `CandidateDemo123!` (see [docs/demo-guide.md](docs/demo-guide.md)).*

---

## 📖 API Documentation & Probes

When the backend is running, explore the interactive OpenAPI specifications:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Liveness Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)
- **Readiness Dependency Probe**: [http://localhost:8000/api/ready](http://localhost:8000/api/ready)

*(Note: API docs can be disabled in production by configuring `DOCS_ENABLED=false`).*

---

## 🧪 Testing & Quality Assurance

### Run Backend Tests (305 Tests Passing)
```powershell
cd backend
.venv\Scripts\pytest
```

### Run Frontend Static Analysis & Production Build
```powershell
cd frontend
npm run lint    # 0 errors
npm run build   # Verified Vite production bundling
```

For complete QA documentation, isolation patterns, and smoke testing procedures, see [docs/testing.md](docs/testing.md).

---

## 🔒 Security Hardening

- **Cryptographic Security**: Passwords hashed with `Argon2id` via `argon2-cffi`. Stateless JWTs signed with `HS256`.
- **Abuse Prevention**: In-process sliding-window rate limiting on login, registration, upload, and AI routes.
- **Upload Hardening**: Real file inspection via magic bytes (`%PDF-`, `PK\x03\x04`), 5MB ceiling, null-byte filename path traversal prevention.
- **Defense-in-Depth Headers**: Custom middleware injecting `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Strict-Transport-Security`, `CSP`, and `Referrer-Policy`.
- **Access Control & IDOR Defense**: Strict object ownership checks preventing users from accessing unauthorized resumes or recruiter notes.

---

## 🚀 Cloud Deployment

CareerPulse includes complete production deployment configurations:
- **Backend**: Render Blueprint ([`render.yaml`](render.yaml)) configured for `0.0.0.0:$PORT` with auto-migration and database linkage.
- **Frontend**: Vercel configuration ([`frontend/vercel.json`](frontend/vercel.json)) supporting direct-link SPA routing rewrites.
- **Database**: Compatible with any managed PostgreSQL service (Supabase, Neon, Render).

Step-by-step cloud deployment instructions and post-deployment checklists are available in [docs/deployment.md](docs/deployment.md).

---

## ⚠️ Known Limitations & Future Enhancements

### Current Real-World Limitations
1. **In-Process Rate Limiter**: Rate limit counters reside in application process memory. While suitable for single-instance deployments, horizontal scaling across multiple instances requires a distributed cache.
2. **Local Resume Storage**: Files are written to a sandboxed directory on the local host filesystem. Cloud serverless deployments require persistent volumes or cloud object storage.
3. **Deterministic NLP vs. LLMs**: The AI pipeline relies on TF-IDF cosine similarity. It does not synthesize free-form generative prose or provide conversational chat capabilities.
4. **Scanned Image Resumes**: Resumes uploaded as pure scanned raster images (non-text PDFs) require OCR pre-processing to extract textual content.

### Planned Enhancements
- **Distributed Caching**: Redis-backed distributed rate limiting and token revocation blacklists.
- **Cloud Object Storage**: AWS S3 / Cloudflare R2 presigned upload URLs for distributed resume storage.
- **OCR Pipeline**: Tesseract/EasyOCR integration to parse scanned image-only PDF resumes.
- **Real-Time Push**: WebSockets / Server-Sent Events (SSE) for instant notification push delivery.
- **Advanced Semantic Embeddings**: Local transformer sentence-embeddings (e.g. `all-MiniLM-L6-v2`) for deeper contextual understanding.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
