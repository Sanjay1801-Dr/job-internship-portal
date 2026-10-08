# CareerPulse REST API Documentation

This inventory documents all active API endpoints exposed by the CareerPulse FastAPI backend service.

---

## Service Information & Standards

- **Base URL (Local)**: `http://localhost:8000/api/v1`
- **Root Health Probes**: `http://localhost:8000/api/health` and `http://localhost:8000/api/ready`
- **Interactive Documentation**: Swagger UI at `/docs` and ReDoc at `/redoc` (controlled via `DOCS_ENABLED` setting)
- **Authentication**: Bearer JWT Token in HTTP `Authorization: Bearer <token>` header
- **Standard Error Response**:
  ```json
  {
    "detail": "Descriptive human-readable error explanation"
  }
  ```

---

## 1. System Health & Probes

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | None | Public | Root service banner and verification |
| `GET` | `/api/health` | None | Public | Lightweight liveness probe reporting service status, version, and database state |
| `GET` | `/api/ready` | None | Public | Readiness probe (HTTP 200 if database responds, HTTP 503 if unavailable) |
| `GET` | `/api/v1/health` | None | Public | Versioned liveness check |
| `GET` | `/api/v1/ready` | None | Public | Versioned readiness check |

---

## 2. Authentication (`/api/v1/auth`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register` | None | Public | Register a new account (`JOB_SEEKER`, `RECRUITER`, or `ADMIN`) |
| `POST` | `/api/v1/auth/login` | None | Public | Authenticate credentials (email + password); returns JWT access token |
| `GET` | `/api/v1/auth/me` | Bearer | Any Authenticated | Retrieve authenticated user's current session identity |

**Rate Limits**:
- `/register`: 10 requests per minute per IP
- `/login`: 15 requests per minute per IP

---

## 3. Users (`/api/v1/users`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/users` | Bearer | `ADMIN` | Paginated list of registered user accounts with filtering |
| `GET` | `/api/v1/users/{id}` | Bearer | Authenticated | Retrieve user profile by ID |
| `POST` | `/api/v1/users` | Bearer | `ADMIN` | Administrative user account creation |
| `PUT` | `/api/v1/users/{id}` | Bearer | Self or `ADMIN` | Update account details (name, phone, profile image) |
| `DELETE`| `/api/v1/users/{id}` | Bearer | `ADMIN` | Deactivate/delete user account |

---

## 4. Candidate Profiles (`/api/v1/profile`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/profile/me` | Bearer | `JOB_SEEKER` | Retrieve candidate profile, skills, experiences, and education |
| `PUT` | `/api/v1/profile/me` | Bearer | `JOB_SEEKER` | Update profile headline, summary, and contact information |
| `GET` | `/api/v1/profile/{user_id}` | Bearer | Authenticated | View public candidate profile |
| `POST` | `/api/v1/profile/experience` | Bearer | `JOB_SEEKER` | Add work experience entry |
| `DELETE`| `/api/v1/profile/experience/{id}`| Bearer | `JOB_SEEKER` | Remove work experience entry |
| `POST` | `/api/v1/profile/education` | Bearer | `JOB_SEEKER` | Add education entry |
| `DELETE`| `/api/v1/profile/education/{id}` | Bearer | `JOB_SEEKER` | Remove education entry |
| `POST` | `/api/v1/profile/skills` | Bearer | `JOB_SEEKER` | Add or update technical skills list |
| `DELETE`| `/api/v1/profile/skills/{id}` | Bearer | `JOB_SEEKER` | Remove technical skill item |

---

## 5. Companies (`/api/v1/companies`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/companies` | None | Public | List verified companies with optional industry search |
| `GET` | `/api/v1/companies/{id}` | None | Public | Get detailed company profile with active postings |
| `POST` | `/api/v1/companies` | Bearer | `RECRUITER`, `ADMIN` | Register an employer/company organization |
| `PUT` | `/api/v1/companies/{id}` | Bearer | Affiliated Recruiter / `ADMIN` | Update company branding, description, website |
| `DELETE`| `/api/v1/companies/{id}` | Bearer | `ADMIN` | Delete company entity |

---

## 6. Job Postings (`/api/v1/jobs`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/jobs` | None | Public | Paginated job search with title, location, employment type, salary filters |
| `GET` | `/api/v1/jobs/{id}` | None | Public | Retrieve job details, description, required skills, and company information |
| `POST` | `/api/v1/jobs` | Bearer | `RECRUITER`, `ADMIN` | Create a new job vacancy posting |
| `PUT` | `/api/v1/jobs/{id}` | Bearer | Creator Recruiter / `ADMIN` | Update job posting content, status, or requirements |
| `DELETE`| `/api/v1/jobs/{id}` | Bearer | Creator Recruiter / `ADMIN` | Remove/archive job posting |

---

## 7. Internship Postings (`/api/v1/internships`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/internships` | None | Public | Browse internships with duration, stipend, and deadline filters |
| `GET` | `/api/v1/internships/{id}` | None | Public | View internship details, duration, stipend, and requirements |
| `POST` | `/api/v1/internships` | Bearer | `RECRUITER`, `ADMIN` | Publish an internship cohort opening |
| `PUT` | `/api/v1/internships/{id}` | Bearer | Creator Recruiter / `ADMIN` | Update internship listing parameters |
| `DELETE`| `/api/v1/internships/{id}` | Bearer | Creator Recruiter / `ADMIN` | Remove internship listing |

---

## 8. Resumes & Document Storage (`/api/v1/resumes`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/resumes/upload` | Bearer | `JOB_SEEKER` | Upload PDF/DOCX resume (magic byte verified, 5MB limit) |
| `GET` | `/api/v1/resumes/me` | Bearer | `JOB_SEEKER` | List uploaded resumes for authenticated candidate |
| `GET` | `/api/v1/resumes/{id}` | Bearer | Owner / Reviewing Recruiter / `ADMIN` | Retrieve resume record metadata |
| `GET` | `/api/v1/resumes/{id}/download` | Bearer | Owner / Reviewing Recruiter / `ADMIN` | Stream encrypted/stored resume document securely |
| `DELETE`| `/api/v1/resumes/{id}` | Bearer | Owner / `ADMIN` | Securely delete resume record and physical file |

**Rate Limit**: 20 uploads per minute per user/IP.

---

## 9. Applications & Lifecycle Tracking (`/api/v1/applications`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/applications` | Bearer | `JOB_SEEKER` | Submit application for a job or internship with attached resume |
| `GET` | `/api/v1/applications/me` | Bearer | `JOB_SEEKER` | Retrieve candidate's active and historical applications |
| `GET` | `/api/v1/applications/recruiter` | Bearer | `RECRUITER` | List applications received for company's job and internship postings |
| `GET` | `/api/v1/applications/{id}` | Bearer | Applicant / Recruiter / `ADMIN` | View full application details with candidate data |
| `PATCH`| `/api/v1/applications/{id}/status`| Bearer | Recruiter / `ADMIN` | Update state (`APPLIED`, `UNDER_REVIEW`, `INTERVIEWING`, `OFFERED`, `REJECTED`) |
| `POST` | `/api/v1/applications/{id}/notes` | Bearer | Recruiter / `ADMIN` | Add internal recruiter evaluation note |
| `GET` | `/api/v1/applications/{id}/history`| Bearer | Applicant / Recruiter / `ADMIN` | View chronological status progression audit trail |

---

## 10. AI Resume Analysis & Matching (`/api/v1/ai`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/ai/analyze-resume` | Bearer | `JOB_SEEKER`, `RECRUITER` | Extract skills, calculate quality score, and assess keyword balance |
| `POST` | `/api/v1/ai/match-job` | Bearer | Any Authenticated | Compute TF-IDF cosine similarity match score between resume and job description |
| `POST` | `/api/v1/ai/skill-gap` | Bearer | Any Authenticated | Identify required skills present vs. missing with actionable recommendations |
| `GET` | `/api/v1/ai/recommendations` | Bearer | `JOB_SEEKER` | Algorithmic job recommendations tailored to candidate resume profile |

**Rate Limit**: 30 requests per minute per user/IP.

---

## 11. Notifications & User Preferences (`/api/v1/notifications`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/notifications` | Bearer | Authenticated | List in-app notifications with unread filter and pagination |
| `GET` | `/api/v1/notifications/unread-count`| Bearer | Authenticated | Fast unread counter for navigation bell badge |
| `GET` | `/api/v1/notifications/{id}` | Bearer | Owner | Retrieve single notification item |
| `PATCH`| `/api/v1/notifications/{id}/read` | Bearer | Owner | Mark notification as read |
| `PATCH`| `/api/v1/notifications/mark-all-read`| Bearer| Owner | Mark all notifications as read in a single batch |
| `DELETE`| `/api/v1/notifications/{id}` | Bearer | Owner | Dismiss/delete notification |
| `GET` | `/api/v1/notifications/preferences` | Bearer | Authenticated | Get user notification preferences (email and in-app toggles) |
| `PATCH`| `/api/v1/notifications/preferences` | Bearer | Authenticated | Update user notification delivery toggles |

---

## 12. Administration & Platform Governance (`/api/v1/admin`)

| Method | Endpoint | Auth | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/admin/stats` | Bearer | `ADMIN` | Platform metrics (total users, postings, applications, match telemetry) |
| `GET` | `/api/v1/admin/users` | Bearer | `ADMIN` | Comprehensive user audit roster |
| `PATCH`| `/api/v1/admin/users/{id}/status` | Bearer | `ADMIN` | Activate or deactivate user accounts |
| `GET` | `/api/v1/admin/companies` | Bearer | `ADMIN` | Company verification queue |
| `PATCH`| `/api/v1/admin/companies/{id}/verify`| Bearer| `ADMIN` | Toggle verified badge status for employer companies |
| `GET` | `/api/v1/admin/jobs` | Bearer | `ADMIN` | Platform-wide job listing moderation |
| `PATCH`| `/api/v1/admin/jobs/{id}/status` | Bearer | `ADMIN` | Publish, suspend, or archive job postings |
| `GET` | `/api/v1/admin/internships` | Bearer | `ADMIN` | Platform-wide internship moderation |
| `PATCH`| `/api/v1/admin/internships/{id}/status`| Bearer| `ADMIN` | Publish, suspend, or archive internship postings |
| `GET` | `/api/v1/admin/applications` | Bearer | `ADMIN` | Platform-wide application pipeline inspection |
