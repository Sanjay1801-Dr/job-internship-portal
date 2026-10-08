# Production Deployment Guide

This guide describes how to deploy the **CareerPulse Full-Stack Job & Internship Portal** to production environments.

> [!IMPORTANT]
> **Status**: Deployment configuration is **prepared and locally validated**. 
> Live cloud deployment verification requires external active cloud provider accounts (Render/Railway, Vercel, Supabase/Neon). 
> This document distinguishes between prepared configuration and post-deployment verification.

---

## Architecture Overview

```
                      ┌────────────────────────────────────────┐
                      │             Vercel Edge                │
                      │     (React 19 + Vite 8 Static SPA)     │
                      │       https://careerpulse.vercel.app   │
                      └──────────────────┬─────────────────────┘
                                         │ HTTPS / REST (CORS)
                                         ▼
                      ┌────────────────────────────────────────┐
                      │       Render / Railway Web Service     │
                      │        (FastAPI + Python 3.12)         │
                      │    https://careerpulse-api.onrender.com│
                      └──────────────────┬─────────────────────┘
                                         │
             ┌───────────────────────────┴───────────────────────────┐
             ▼                                                       ▼
┌─────────────────────────┐                             ┌─────────────────────────┐
│   Managed PostgreSQL    │                             │  Sandboxed Filesystem   │
│  (Neon / Supabase RDS)  │                             │ (Private Resume Storage)│
└─────────────────────────┘                             └─────────────────────────┘
```

---

## 1. Backend Deployment (Render or Railway)

### Environment Variables
Configure these variables in your Render / Railway Web Service dashboard:

| Variable | Example Value | Description |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `production` | Enables strict production configuration validation |
| `DEBUG` | `false` | Disables debug mode and verbose stack traces |
| `DOCS_ENABLED` | `true` (or `false`) | Toggle public Swagger UI (`/docs`) in production |
| `DATABASE_URL` | `postgresql+psycopg2://...` | Connection URI to managed PostgreSQL |
| `SECRET_KEY` | `(32+ character random hex)` | Cryptographic secret for signing JWT tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT token lifetime |
| `ALLOWED_ORIGINS` | `https://your-frontend.vercel.app` | Comma-separated list of allowed frontend origins |
| `RESUME_STORAGE_PATH` | `./storage/resumes` | Directory path for candidate resume files |
| `MAX_RESUME_SIZE_MB` | `5` | File upload ceiling (megabytes) |
| `RATE_LIMIT_ENABLED` | `true` | Sliding-window abuse mitigation |
| `SECURITY_HEADERS_ENABLED` | `true` | Injects CSP, X-Frame-Options, nosniff headers |
| `EMAIL_ENABLED` | `true` (or `false`) | Enables transactional SMTP email delivery |
| `SMTP_HOST` | `smtp.gmail.com` (or SendGrid/Postmark) | Outbound SMTP server |
| `SMTP_PORT` | `587` | Outbound SMTP TLS port |
| `SMTP_USERNAME` | `your-email@gmail.com` | SMTP credential username |
| `SMTP_PASSWORD` | `your-app-password` | SMTP credential password / API key |
| `EMAIL_FROM` | `noreply@careerpulse.com` | Verified sender address |
| `SMTP_USE_TLS` | `true` | Enforce STARTTLS encryption |

### Build & Start Commands
- **Root Directory**: `backend`
- **Build Command**:
  ```bash
  pip install -r requirements.txt && alembic upgrade head
  ```
- **Start Command**:
  ```bash
  uvicorn app.main:app --host 0.0.0.0 --port $PORT
  ```
- **Health Check Path**: `/api/health`

### Automatic Render Blueprint Deployment
The repository includes a ready-to-use [`render.yaml`](../render.yaml) at the repository root. When connecting your GitHub repository to Render:
1. Select **New** → **Blueprint**.
2. Select your repository.
3. Render automatically creates both the managed PostgreSQL database and the FastAPI web service with linked environment bindings.

---

## 2. Frontend Deployment (Vercel)

### Configuration & Routing
The frontend includes a [`frontend/vercel.json`](../frontend/vercel.json) file with rewrite rules to ensure Single Page Application (SPA) routing functions properly on direct page reloads:

```json
{
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

### Environment Variables
Set the following environment variable in your Vercel Project Settings:

| Variable | Production Value | Description |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | `https://careerpulse-api.onrender.com` | Deployed backend URL (without trailing slash) |

### Build Settings
- **Framework Preset**: `Vite`
- **Root Directory**: `frontend`
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Install Command**: `npm install`

---

## 3. Database Deployment (Managed PostgreSQL)

### Requirements
- Managed PostgreSQL 14+ (Supabase, Neon, AWS RDS, or Render PostgreSQL).
- Production requires SSL connections (`?sslmode=require`).
- Connection URI format:
  ```
  postgresql+psycopg2://<user>:<password>@<host>:5432/<dbname>?sslmode=require
  ```
  *(Note: Backend automatically converts legacy `postgres://` URLs to `postgresql+psycopg2://`).*

### Migration Execution
Migrations are handled via Alembic. Always execute migrations before starting web traffic:
```bash
alembic upgrade head
```
The migration chain is linear and verified (`f3c5d7e9b1a2 (head)`). Never execute destructive migrations (`drop_all`) on a production database.

---

## 4. File Storage & Security Considerations

### Local File Storage vs. Cloud Object Storage
- The current implementation stores resume files privately in `./storage/resumes/` on the local server filesystem.
- **For single-instance deployments** (such as Render with persistent disk), this functions seamlessly.
- **For ephemeral/multi-instance serverless deployments**, files are transient unless an S3-compatible object store (AWS S3, Cloudflare R2) is configured. This is documented as a future enhancement.
- Resumes are **never served directly via static public URLs**. All downloads are gated through the authenticated `/api/v1/resumes/{id}/download` endpoint with strict role-based ownership checks.

---

## 5. Post-Deployment Verification Checklist

Once deployed to your chosen cloud provider, perform this verification sequence:

### System & Health Verification
- [ ] `GET /api/health` returns `200 OK` with `status: "healthy"` and `database: "connected"`.
- [ ] `GET /api/ready` returns `200 OK` with `status: "ready"`.
- [ ] Response headers include `X-Content-Type-Options: nosniff` and `X-Frame-Options: DENY`.
- [ ] OpenAPI documentation is accessible at `/docs` (or hidden if `DOCS_ENABLED=false`).

### Candidate Journey
- [ ] Register a new Jobseeker account via the frontend.
- [ ] Verify automatic login and redirect to candidate dashboard.
- [ ] Navigate to `/profile` and add experience, education, and skills.
- [ ] Upload a PDF resume at `/resumes` (confirm file size and magic byte validation).
- [ ] Run AI Resume Analysis at `/ai` and review extracted skills and quality score.
- [ ] Search jobs at `/jobs` using filter parameters (keyword, location, employment type).
- [ ] Submit an application with cover letter and attached resume.
- [ ] Confirm in-app notification appears on the notification bell (`/notifications`).

### Recruiter Journey
- [ ] Register a new Recruiter account.
- [ ] Create and verify company profile at `/recruiter/company`.
- [ ] Publish a new Job opening and Internship listing.
- [ ] Navigate to `/recruiter/applications` and view candidate applications.
- [ ] Update application status from `APPLIED` to `UNDER_REVIEW` and add an internal note.
- [ ] Confirm the candidate receives an in-app status update notification.

### Administrator Journey
- [ ] Log in with an `ADMIN` role account.
- [ ] Access `/admin` overview and confirm metrics reflect live statistics.
- [ ] Inspect user roster (`/admin/users`) and moderate test accounts.
- [ ] Verify company profile at `/admin/companies`.
- [ ] Audit platform-wide job listings and applications.

---

## Limitations & Production Considerations

1. **In-Process Rate Limiter**: Rate limits are currently maintained in application process memory. In a multi-worker or horizontally scaled cluster, a centralized Redis instance should back the sliding window counter.
2. **Local Resume Storage**: Uploaded resumes persist on the container filesystem. Cloud deployments should attach persistent volumes or migrate to S3/R2 storage.
3. **Deterministic NLP vs. LLM**: The AI engine uses fast, explainable, deterministic algorithms (TF-IDF and cosine similarity via `scikit-learn`). It does not require paid third-party LLM APIs, ensuring zero external API cost and guaranteed reproducibility.
