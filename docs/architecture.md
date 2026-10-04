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
                      |       PostgreSQL            |
                      +-----------------------------+
```

## 2. Directory Structure

```
job-internship-portal/
├── frontend/             # React SPA (Vite, React Router, Tailwind, Axios)
│   ├── public/           # Static assets
│   ├── src/
│   │   ├── assets/       # Media, images, SVGs
│   │   ├── components/   # Reusable UI & layout components
│   │   ├── context/      # React contexts (Auth, Theme, etc. in future phases)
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
│   ├── tailwind.config.js# Tailwind configuration
│   └── vite.config.js    # Vite configuration
│
├── backend/              # FastAPI REST backend
│   ├── app/
│   │   ├── api/          # Route handlers & endpoints (v1 health, etc.)
│   │   ├── core/         # Settings, security, config
│   │   ├── database/     # DB engine and session handling
│   │   ├── models/       # SQLAlchemy ORM models (Phase 2+)
│   │   ├── schemas/      # Pydantic schemas / DTOs
│   │   ├── services/     # Business logic layer
│   │   ├── utils/        # Utility functions
│   │   └── main.py       # FastAPI application entrypoint
│   ├── tests/            # Test suite (pytest)
│   ├── requirements.txt  # Python backend dependencies
│   └── .env.example      # Backend environment variable template
│
├── docs/                 # Project documentation & architectural plans
├── .gitignore            # Git ignore specification
├── .env.example          # Root environment template
└── README.md             # Project documentation and developer guide
```

## 3. Current Phase: Phase 1
- **Phase 1 Goal**: Foundation and initial setup.
- Scaffolding backend and frontend with clean modular architectures.
- Verified health-check and root endpoints.
- Modern landing page with responsive navigation and basic routing.
- Zero future-phase leakage (no database tables or premature auth logic).
