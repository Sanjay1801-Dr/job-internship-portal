# CareerPulse Testing & Quality Assurance Guide

**Phase 16: Production-Ready Test Strategy, Automation, and Quality Verification**  
**Application**: Full-Stack Job & Internship Portal (CareerPulse)  

---

## 1. Quick Verification Commands

### Backend Automated Test Suite
```powershell
# Run the complete test suite (305 tests)
cd backend
.venv\Scripts\pytest

# Run with verbose output and timing profile
.venv\Scripts\pytest -v --durations=10

# Run dedicated Phase 15 & 16 Security and System Configuration suite
.venv\Scripts\pytest tests/test_security.py tests/test_api.py -v
```

### Frontend Build & Linting Verification
```powershell
cd frontend

# Production SPA bundling
npm run build

# Static analysis & linter (0 errors)
npm run lint
```

### Database Migration Head Verification
```powershell
cd backend
.venv\Scripts\alembic heads
# Expected output: f3c5d7e9b1a2 (head)
```

---

## 2. Test Architecture & Structure

The backend test suite is architected around isolated, in-memory execution using SQLite with foreign key enforcement and dynamic session mocking to prevent persistent disk side-effects.

```
backend/tests/
├── conftest.py                   # Pytest fixtures & rate limiter state cleanup
├── test_admin.py                 # Admin dashboard, audit metrics & moderation (32 tests)
├── test_ai.py                    # NLP parsing, matching & recommendations (39 tests)
├── test_api.py                   # API router integration, readiness & prod config (4 tests)
├── test_application_tracking.py  # Application timelines, withdrawal & statuses (22 tests)
├── test_applications.py          # Application submission & recruiter review (12 tests)
├── test_auth.py                  # Authentication, JWT, Argon2id & roles (21 tests)
├── test_company.py               # Company registration, profiles & completion (12 tests)
├── test_database.py              # Database session, transactions & rollback (9 tests)
├── test_notifications.py         # Notification dispatch, read states & preferences (34 tests)
├── test_postings.py              # Job & internship CRUD, lifecycle & permissions (9 tests)
├── test_profile.py               # Candidate profiles, education, experience, skills (9 tests)
├── test_resumes.py               # Resume upload, magic bytes, storage & deletion (28 tests)
├── test_schemas.py               # Pydantic schema validation & bounds (4 tests)
├── test_search.py                # Multi-faceted search, filters & relevance (10 tests)
├── test_security.py              # Security hardening, injections, path traversal (48 tests)
└── test_v1_api.py                # V1 API router mounting, health & readiness (12 tests)
```

**Total Active Suite**: **305 Tests Passing** (100% pass rate).

---

## 3. Test Isolation & Design Patterns

1. **In-Memory SQLite Engine**:
   Tests run against an in-memory SQLite database instance (`sqlite:///:memory:`) configured with `StaticPool` and `PRAGMA foreign_keys = ON`.
2. **Dynamic Dependency Overrides**:
   FastAPI's dependency injection (`app.dependency_overrides[get_db]`) replaces the live database session with the isolated test session fixture.
3. **Automatic Rate Limiter Reset**:
   The `clean_rate_limits` autouse fixture in `conftest.py` executes before and after every test function, preventing 429 rate limit contamination across the suite.
4. **File Storage Mocking**:
   Resume upload tests write into a temporary, sandboxed scratch directory cleaned up after test completion.

---

## 4. Production Configuration & Security Testing

The test suite validates defense-in-depth security properties:
- **Production Settings Validation**: Asserts that `ENVIRONMENT=production` fails safely if `SECRET_KEY` is default/weak or if `DATABASE_URL` targets localhost or SQLite.
- **Health & Readiness Endpoints**:
  - `GET /api/health` asserts service name, version, and database status without exposing credentials or internal paths.
  - `GET /api/ready` confirms dependency availability and reports HTTP 503 if the database is unreachable.
- **Cryptographic Security**: Confirms password hashing adheres to Argon2id and JWT signing uses HS256 with timestamp bounds.
- **Upload Hardening**: Enforces magic-byte verification (PDF `%PDF-` signature and ZIP/DOCX signatures), rejecting executable masquerades or corrupt files.
- **Authorization & Ownership**: Proves that candidate resumes and application notes cannot be accessed or manipulated by unauthorized roles or other users.

---

## 5. Post-Deployment Smoke Testing Checklist

When deploying to staging or production, execute this rapid smoke test sequence:

| Step | Target Endpoint / Action | Expected Result |
| :--- | :--- | :--- |
| **1. Liveness Probe** | `GET /api/health` | HTTP 200, `status: "healthy"` |
| **2. Readiness Probe** | `GET /api/ready` | HTTP 200, `status: "ready"` |
| **3. Registration** | `POST /api/v1/auth/register` | HTTP 201, User created |
| **4. Authentication** | `POST /api/v1/auth/login` | HTTP 200, JWT token returned |
| **5. Candidate Profile**| `GET /api/v1/profile/me` | HTTP 200 with profile structure |
| **6. Job Search** | `GET /api/v1/jobs` | HTTP 200 with paginated postings |
| **7. Resume Upload** | `POST /api/v1/resumes/upload` | HTTP 201, Resume metadata stored |
| **8. AI Analysis** | `POST /api/v1/ai/analyze-resume` | HTTP 200, Extracted skills & score |
| **9. Application** | `POST /api/v1/applications` | HTTP 201, Status `APPLIED` |
| **10. Notifications**| `GET /api/v1/notifications` | HTTP 200 with unread notification |
| **11. Recruiter View**| `GET /api/v1/applications/recruiter` | HTTP 200 listing received application |
| **12. Admin Stats** | `GET /api/v1/admin/stats` | HTTP 200 with aggregate metrics |
