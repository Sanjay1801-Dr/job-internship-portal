# CareerPulse Testing & Quality Assurance Guide

**Phase 15: Comprehensive Test Strategy, Automation, and Security Verification**  
**Application**: Full-Stack Job & Internship Portal (CareerPulse)  

---

## 1. Quick Commands

### Backend Tests
```bash
# Run entire test suite (302 tests)
backend\.venv\Scripts\pytest backend/tests

# Run dedicated Phase 15 security suite (48 tests)
backend\.venv\Scripts\pytest backend/tests/test_security.py -v

# Run with verbose output and timing
backend\.venv\Scripts\pytest backend/tests -v --durations=10
```

### Frontend Build & Lint
```bash
cd frontend

# Run production build
npm run build

# Run linter
npm run lint
```

---

## 2. Test Architecture

The testing suite is designed around isolated test execution, fast in-memory execution, and comprehensive regression prevention.

```
backend/tests/
├── conftest.py                   # Global pytest fixtures & rate limiter reset
├── test_security.py              # Phase 15 dedicated security test suite (48 tests)
├── test_admin.py                 # Admin dashboard, audit metrics & moderation
├── test_ai.py                    # NLP parsing, matching & recommendation tests
├── test_api.py                   # API router integration & health checks
├── test_application_tracking.py  # Application timelines, withdrawal & statuses
├── test_applications.py          # Application submission & recruiter review
├── test_auth.py                  # Authentication, JWT, Argon2id & roles
├── test_company.py               # Company registration, profiles & completion
├── test_database.py              # Database session, transactions & rollback
├── test_notifications.py         # Notification dispatch, read states & preferences
├── test_postings.py              # Job & internship CRUD, lifecycle & permissions
├── test_profile.py               # Candidate profiles, education, experience, skills
├── test_resumes.py               # Resume upload, magic bytes, storage & deletion
├── test_schemas.py               # Pydantic schema validation & bounds
├── test_search.py                # Multi-faceted search, filters & relevance
└── test_v1_api.py                # V1 API router mounting & smoke tests
```

---

## 3. SQLite In-Memory Test Isolation vs. PostgreSQL Production

### SQLite Test Isolation
- **Speed & Hermeticism**: Tests run in-memory using `sqlite:///:memory:` with `StaticPool` and `PRAGMA foreign_keys=ON`.
- **Zero Local Footprint**: Tests execute independently without requiring an external PostgreSQL daemon or active network connections.
- **Per-Test Database Lifecycle**: Fixtures invoke `Base.metadata.create_all(bind=engine)` and drop all tables on teardown, preventing state leakage between tests.
- **Autouse Rate Limiter Reset**: `conftest.py` automatically clears all in-process sliding window rate limits before and after every test, preventing false-positive HTTP 429 throttling during rapid test execution while still enabling targeted rate limit tests.

### PostgreSQL Production Architecture
- **Data Engine**: PostgreSQL 15+ with standard ACID compliance.
- **Connection Driver**: `psycopg2` with SQLAlchemy 2.0 connection pooling (`QueuePool`).
- **Migrations**: Alembic manages schema versioning with sequential linear revisions (`alembic/versions/`).
- **Data Types**: Native JSONB support (with fallback JSON in SQLite), indexed foreign keys, and cascading deletes.

---

## 4. Security Test Coverage (`test_security.py`)

The Phase 15 dedicated test suite contains **48 high-value security tests** categorized across 10 critical domains:

1. **Authentication Hardening (8 tests)**:
   - Missing token rejection (401)
   - Malformed bearer token handling (401)
   - Forged signature rejection (401)
   - Expired JWT token handling (401)
   - Deactivated account blocked from authenticated APIs (403)
   - Password hashes never exposed in `/me` or login responses
   - Generic 401 response on invalid credentials to prevent account enumeration
   - Jobseeker forbidden from recruiter management endpoints (403)

2. **Authorization & IDOR Protection (10 tests)**:
   - Candidate cannot view another user's details via `/users/{id}` (403)
   - Admin oversight allows viewing user details without credential leaks (200)
   - Candidate cannot view another candidate's resume metadata (403)
   - Candidate cannot download another candidate's resume (403)
   - Candidate cannot view another candidate's application (403)
   - Candidate cannot withdraw another candidate's application (403)
   - Recruiter cannot view applications for competitor companies (403)
   - Recruiter cannot mutate postings of another company (403)
   - Recruiter cannot modify another company's profile (403)
   - Candidate cannot access another user's notifications (403)

3. **Notification & Email Security (4 tests)**:
   - Notification preferences strictly isolated between users
   - Marking notifications as read enforces ownership (403)
   - Email dispatch service redacts secrets and credentials
   - Email delivery failure does not crash API endpoints

4. **File Upload Security (6 tests)**:
   - Path traversal in upload filenames sanitized to prevent directory escapes
   - Null-byte poison filenames strictly rejected (422)
   - Dangerous executable extensions (.exe, .php, .sh) rejected (422)
   - Corrupted/spoofed PDF magic signature rejected (422)
   - Corrupted/non-zip DOCX archives rejected (422)
   - Oversized files (> 5MB) rejected with Payload Too Large (413)

5. **Input Validation & Schemas (6 tests)**:
   - Dangerous URI schemes (`javascript:`, `data:`) rejected in profile URLs (422)
   - Negative pagination page numbers rejected (422)
   - Unbounded pagination page sizes (> 100) rejected (422)
   - Invalid enum values rejected (422)
   - Oversized strings rejected according to max length constraints (422)
   - Non-integer path identifiers rejected with clean validation error (422)

6. **SQL Injection & Database Safety (3 tests)**:
   - SQL injection query strings in keyword searches execute safely
   - SQL wildcard character abuse (e.g. repeated `%`, `_`) executes safely
   - Malicious sorting field names safely rejected by Enum schema validation and service fallback

7. **Security Headers & CORS (3 tests)**:
   - `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `X-XSS-Protection` present on all responses
   - Strict `Content-Security-Policy` header enforced
   - Untrusted origins rejected by CORS middleware without wildcard exposure

8. **AI Endpoint Security (3 tests)**:
   - Candidate cannot analyze another candidate's resume (403)
   - Recruiter forbidden from arbitrary candidate resume analysis (403)
   - AI text processing safely bounded by `AI_MAX_TEXT_LENGTH`

9. **Rate Limiting & Abuse Protection (3 tests)**:
   - Exceeding configured rate limit returns HTTP 429 Too Many Requests
   - HTTP 429 response includes standard `Retry-After` header
   - Sliding window memory entries periodically pruned to prevent memory growth

10. **Global Safe Error Handling (2 tests)**:
    - Unhandled exceptions return sanitized HTTP 500 without leaking stack traces or internal paths
    - Missing resources return clean HTTP 404 without internal server errors

---

## 5. Known Limitations

1. **In-Process Rate Limiter**: The current rate limiter runs in-process in Python application memory. In single-instance deployments, this is optimal and dependency-free. In horizontally scaled multi-worker or multi-server production environments, rate limiting should be backed by Redis or handled upstream via an API Gateway or Reverse Proxy (e.g., NGINX, Cloudflare).
2. **Local AI Execution**: NLP analysis and recommendation scoring run locally via Python text processing and regex heuristics without paid external APIs. High concurrency may benefit from background worker queuing if scaled to millions of users.
3. **Local File Storage**: Resume storage defaults to local filesystem storage (`storage/resumes`). For distributed container deployments (Kubernetes, AWS ECS), storage should map to an S3-compatible object store or shared NFS volume.
