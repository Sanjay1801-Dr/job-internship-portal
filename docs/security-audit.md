# CareerPulse Security Audit & Hardening Matrix

**Phase 15: Security Hardening, Verification, and Reliability Audit**  
**Application**: Full-Stack Job & Internship Portal (CareerPulse)  
**Date**: October 2026  
**Auditor**: Antigravity Automated Security Audit & Pair Programming Suite  
**Status**: APPROVED & HARDENED  

---

## 1. Executive Summary

A comprehensive, end-to-end security audit of the CareerPulse platform was performed across backend APIs, ORM database layers, authentication/authorization flows, file upload processing, AI services, asynchronous event dispatch, and React client architecture.

Every identified vulnerability and weakness was systematically categorized by severity (**CRITICAL**, **HIGH**, **MEDIUM**, **LOW**) and remediated with server-authoritative controls, strict input validation schemas, HTTP security headers, in-process rate limiting, and 48 automated regression security tests (`backend/tests/test_security.py`).

---

## 2. Security Audit Matrix

| ID | Security Area | Current Implementation | Risk Identified | Severity | Fix Applied | Verification / Test |
|---|---|---|---|---|---|---|
| **SEC-01** | **Authentication: Revoked Accounts** | `get_current_user` validated JWT claims and loaded user by ID from DB, but did not check `is_active` flag before role checks. | Deactivated or suspended users could continue making API calls until their JWT token expired. | **HIGH** | Added explicit `if not user.is_active: raise HTTPException(403, "User account is deactivated.")` in `get_current_user` dependency. | `test_auth_deactivated_account_cannot_access_apis` |
| **SEC-02** | **Authorization: User Details IDOR** | `GET /api/v1/users/{user_id}` returned user metadata for any valid authenticated user ID. | Authenticated jobseeker or recruiter could enumerate all user profiles, names, and contact details across the platform. | **HIGH** | Enforced strict access control: request allowed only if `current_user.id == user_id` or `current_user.role == UserRole.ADMIN`. Non-owners receive HTTP 403. | `test_idor_jobseeker_cannot_view_another_user_details`, `test_idor_admin_can_view_any_user_details` |
| **SEC-03** | **Input Validation: XSS / Malicious URIs** | Profile URLs (website, LinkedIn, GitHub, portfolio, image) accepted arbitrary strings up to 512 characters. | Attackers could store `javascript:...` or `data:...` URIs, leading to Stored XSS when clicked in recruiter or public views. | **HIGH** | Added `validate_safe_url` Pydantic validator rejecting dangerous schemes (`javascript:`, `data:`, `vbscript:`) with HTTP 422. Added client-side `getSafeUrl()` and `rel="noopener noreferrer"`. | `test_validation_javascript_url_rejected_in_profile` |
| **SEC-04** | **File Upload: Null Byte Poisoning** | `sanitize_filename` stripped control characters, but did not reject raw filenames containing null byte sequences (`\x00`). | Potential null-byte poisoning attacks targeting POSIX file-system APIs or legacy storage handlers. | **MEDIUM** | In `resume_service.upload_resume`, `replace_resume`, and `validate_file`, added explicit check: if `\x00` in filename, immediately reject with HTTP 422. | `test_file_upload_null_byte_filename_rejected` |
| **SEC-05** | **File Upload: Path Traversal & MIME Spoofing** | Original filename was saved directly; storage used internal UUIDs, but extension checking relied only on filename split. | Path traversal (`../../etc/passwd`), double extensions (`test.pdf.exe`), and MIME-type spoofing (fake content header with executable bytes). | **CRITICAL** | Enforced 3-tier validation: (1) path normalization with `os.path.basename` and regex sanitization, (2) magic byte signature verification (`%PDF-` for PDF, Zip Central Directory with Word XML for DOCX), (3) strict 5MB size limit. Files always stored under safe random UUIDs. | `test_file_upload_path_traversal_filename_sanitized`, `test_file_upload_executable_extension_rejected`, `test_file_upload_corrupted_pdf_signature_rejected`, `test_file_upload_corrupted_docx_archive_rejected`, `test_file_upload_oversized_file_rejected` |
| **SEC-06** | **Abuse & DoS: Rate Limiting** | Endpoints had no rate limiting, allowing unlimited requests from single clients. | Brute-force attacks against `/auth/login`, spam registrations on `/auth/register`, disk exhaustion via `/resumes`, and CPU exhaustion via NLP `/ai` endpoints. | **HIGH** | Implemented `InProcessRateLimiter` sliding window rate limiter with sliding deque, automatic timestamp pruning, configurable limits per minute, HTTP 429 response, and `Retry-After` header. | `test_rate_limiter_exceeding_limit_returns_429`, `test_rate_limiter_includes_retry_after_header`, `test_rate_limiter_memory_cleanup_does_not_grow_unbounded` |
| **SEC-07** | **HTTP Security Headers** | Default FastAPI responses did not send defense-in-depth security headers. | Vulnerability to clickjacking, MIME type sniffing, script execution via malicious embeddings, and referrer leakage. | **MEDIUM** | Implemented `SecurityHeadersMiddleware` injecting: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, `X-XSS-Protection: 1; mode=block`, and strict `Content-Security-Policy`. | `test_security_headers_present_in_responses`, `test_content_security_policy_header_enforced` |
| **SEC-08** | **CORS Configuration** | Allowed origins were configurable, but lacked strict enforcement against untrusted domains. | Cross-origin request forgery or credential theft from untrusted origins. | **MEDIUM** | Validated origin whitelist; untrusted origins do not receive `Access-Control-Allow-Origin` headers. Wildcard `*` prohibited in production. | `test_cors_disallows_arbitrary_unconfigured_origins` |
| **SEC-09** | **Error Handling & Information Disclosure** | Unhandled server exceptions could leak python stack traces, database schema details, or server paths. | Attackers gain insight into internal architecture, packages, and directory structures. | **HIGH** | Added global exception handlers in `main.py` for `StarletteHTTPException`, `RequestValidationError` (using `jsonable_encoder`), and generic `Exception` returning clean sanitized JSON without stack traces. | `test_unhandled_exception_returns_500_without_stack_trace`, `test_nonexistent_resource_returns_clean_404` |
| **SEC-10** | **Credential Exposure: Password Hashes** | User entity schemas and responses were audited to guarantee password hashes are never serialized. | Exposure of Argon2id password hashes to API clients or logs. | **CRITICAL** | User models exclude password hash from Pydantic `UserResponse` and `UserBase`. Verified in all auth endpoints. | `test_auth_password_hash_never_exposed_in_me_or_login` |
| **SEC-11** | **SQL Injection / Parameter Safety** | Audited all database interaction across services for raw SQL or unsafe string formatting. | SQL injection vulnerabilities allowing unauthorized data extraction or modification. | **CRITICAL** | 100% of queries use SQLAlchemy 2.0 type-safe constructs (`select()`, `where()`, `func()`, `order_by()`). Search filters use parameterized `ilike()`. Sorting uses strict whitelist with safe default fallback. | `test_sql_injection_search_query_characters_safe`, `test_sql_injection_wildcard_abuse_safe`, `test_sorting_whitelist_arbitrary_column_safe` |
| **SEC-12** | **Authorization: Recruiter Company Isolation** | Evaluated recruiter operations on jobs, internships, applications, and company records. | Recruiter modifying or viewing postings and candidate applications belonging to competitor companies. | **HIGH** | Service layer verifies `current_user.company_id == target.company_id` on all mutations and reads. Non-owners receive HTTP 403 Forbidden. | `test_idor_recruiter_cannot_view_another_company_applications`, `test_idor_recruiter_cannot_update_another_company_posting`, `test_idor_recruiter_cannot_update_another_company_profile` |
| **SEC-13** | **Authorization: Candidate Application & Resume IDOR** | Audited candidate application tracking and resume endpoints. | Jobseekers downloading competitor candidate resumes or modifying another candidate's application. | **HIGH** | `get_user_resume` and `get_application_by_id` verify that `current_user.id == resource.user_id`. Resume downloads require candidate ownership or recruiter affiliation with the posting company. | `test_idor_jobseeker_cannot_access_another_candidate_resumes`, `test_idor_jobseeker_cannot_download_another_candidate_resume`, `test_idor_jobseeker_cannot_view_another_candidate_application`, `test_idor_jobseeker_cannot_withdraw_another_candidate_application` |
| **SEC-14** | **Notification & Preference Isolation** | Audited notifications and email preferences endpoints. | User reading another user's notifications or modifying notification delivery channels. | **MEDIUM** | All queries enforce `Notification.user_id == current_user.id` and `NotificationPreference.user_id == current_user.id`. Cross-user access returns HTTP 403 Forbidden. | `test_notification_preference_isolation`, `test_notification_mark_as_read_ownership_enforced` |
| **SEC-15** | **AI Endpoint Security & Privacy** | Audited Phase 13 NLP parsing, analysis, and matching endpoints. | Recruiters arbitrarily inspecting private candidate resumes or candidates exhausting NLP compute with unbounded input. | **HIGH** | Restricted career AI analysis to candidate owners and admins. Enforced `AI_MAX_TEXT_LENGTH = 50,000` text truncation. Bounded recommendation limits (max 50). Rate limited to 30 req/min. | `test_ai_unauthorized_candidate_cannot_analyze_foreign_resume`, `test_ai_recruiter_forbidden_from_arbitrary_candidate_resume_analysis`, `test_ai_bounded_input_length` |
| **SEC-16** | **XSS & Output Safety** | Audited React components and HTML rendering in frontend. | Cross-site scripting (DOM-based or stored) via rich text injection. | **MEDIUM** | Frontend uses zero `dangerouslySetInnerHTML`. All job descriptions, cover letters, and notes are rendered as escaped React text nodes. Links use sanitized `getSafeUrl()` with `rel="noopener noreferrer"`. | Verified via static grep and frontend unit build. |

---

## 3. Logging & Secret Hygiene Policy

To prevent sensitive credential leakage and protect personal data:

1. **Passwords and Hashes**: Plaintext passwords and Argon2id password hashes are **NEVER** logged under any log level.
2. **Tokens and Headers**: Authorization headers (`Bearer ...`) and raw JWT tokens are excluded from all request logs.
3. **SMTP Credentials**: SMTP passwords and usernames are loaded exclusively from environment variables and never logged or exposed via API status endpoints.
4. **Resume Text**: Candidate resume text and parsed NLP token streams are not written to application logs.
5. **Redaction**: In production environments, any logging of request bodies must mask sensitive fields (`password`, `token`, `secret`, `credit_card`).
6. **Unhandled Exceptions**: Server-side error logging (`logger.error`) captures sanitized exception summaries without exposing internal filesystem paths or database credentials to clients.

---

## 4. Rate Limiting Architecture

- **Engine**: `InProcessRateLimiter` (`backend/app/core/rate_limiter.py`).
- **Algorithm**: Sliding window using Python `collections.deque` with `threading.Lock` thread safety.
- **Auto-Pruning**: Periodic cleanup sweeps remove inactive keys older than the window, preventing unbounded memory growth.
- **HTTP Response**: Exceeding the threshold returns HTTP `429 Too Many Requests` with:
  ```json
  {
    "detail": "Rate limit exceeded. Try again in 42 seconds."
  }
  ```
  and response header `Retry-After: 42`.
- **Protected Endpoints**:
  - `POST /api/v1/auth/login`: 15 requests / minute
  - `POST /api/v1/auth/register`: 10 requests / minute
  - `POST /api/v1/resumes`: 20 requests / minute
  - `POST /api/v1/ai/resumes/{id}/analyze`: 30 requests / minute
  - `GET /api/v1/ai/recommendations/*`: 30 requests / minute
- **Production Note**: In single-instance deployment, in-process rate limiting is lightweight and dependency-free. For multi-instance load-balanced production clusters, rate limiting should be delegated to Redis or an upstream API gateway (e.g., NGINX, Cloudflare, Traefik).
