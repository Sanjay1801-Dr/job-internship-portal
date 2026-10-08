import os
from typing import List, Optional, Union
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Job & Internship Portal API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Production-ready backend API for Job & Internship Portal"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    DOCS_ENABLED: bool = True
    
    # Server Binding
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS
    ALLOWED_ORIGINS: Union[str, List[str]] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]
    CORS_ORIGINS: Optional[Union[str, List[str]]] = None
    FRONTEND_URL: Optional[str] = None
    
    @field_validator("ALLOWED_ORIGINS", "CORS_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: Union[str, List[str]]) -> Optional[List[str]]:
        if v is None:
            return None
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/job_portal"
    SECRET_KEY: str = "temporary-development-secret-key-replace-in-production"
    JWT_SECRET_KEY: Optional[str] = None
    ALGORITHM: str = "HS256"
    JWT_ALGORITHM: Optional[str] = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Resume & Storage Configuration (Phase 10)
    RESUME_STORAGE_PATH: str = "storage/resumes"
    MAX_RESUME_SIZE_MB: int = 5
    MAX_UPLOAD_SIZE: Optional[int] = None

    # AI Configuration (Phase 13)
    AI_ENABLED: bool = True
    AI_MATCH_THRESHOLD: float = 0.60
    AI_MAX_TEXT_LENGTH: int = 50000
    AI_RECOMMENDATION_LIMIT: int = 50

    # Email / Notification Configuration (Phase 14)
    EMAIL_ENABLED: bool = False
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "noreply@careerpulse.com"
    SMTP_FROM_EMAIL: Optional[str] = None
    SMTP_USE_TLS: bool = True

    # Security & Rate Limiting Configuration (Phase 15)
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_LOGIN_PER_MINUTE: int = 15
    RATE_LIMIT_REGISTER_PER_MINUTE: int = 10

    RATE_LIMIT_UPLOAD_PER_MINUTE: int = 20
    RATE_LIMIT_AI_PER_MINUTE: int = 30
    MAX_PAGE_SIZE: int = 100
    SECURITY_HEADERS_ENABLED: bool = True

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: str) -> str:
        if isinstance(v, str):
            if v.startswith("postgres://"):
                return v.replace("postgres://", "postgresql+psycopg2://", 1)
            elif v.startswith("postgresql://") and not v.startswith("postgresql+"):
                return v.replace("postgresql://", "postgresql+psycopg2://", 1)
        return v

    @model_validator(mode="after")
    def validate_production_configuration(self) -> "Settings":
        """
        Validate that critical production configuration requirements are met.
        Normalizes deployment alias variables and fails safely on missing secrets.
        """
        # Reconcile deployment aliases
        if self.JWT_SECRET_KEY:
            self.SECRET_KEY = self.JWT_SECRET_KEY
        if self.JWT_ALGORITHM:
            self.ALGORITHM = self.JWT_ALGORITHM
        if self.CORS_ORIGINS:
            self.ALLOWED_ORIGINS = self.CORS_ORIGINS
        if self.FRONTEND_URL:
            if isinstance(self.ALLOWED_ORIGINS, list) and self.FRONTEND_URL not in self.ALLOWED_ORIGINS:
                self.ALLOWED_ORIGINS.append(self.FRONTEND_URL)
        if self.SMTP_FROM_EMAIL:
            self.EMAIL_FROM = self.SMTP_FROM_EMAIL
        if self.MAX_UPLOAD_SIZE:
            self.MAX_RESUME_SIZE_MB = self.MAX_UPLOAD_SIZE

        if self.ENVIRONMENT.lower() in ("production", "prod"):
            # Enforce non-default JWT secret
            if (
                not self.SECRET_KEY
                or self.SECRET_KEY == "temporary-development-secret-key-replace-in-production"
                or len(self.SECRET_KEY) < 32
            ):
                raise ValueError(
                    "Production configuration error: SECRET_KEY must be explicitly set to a "
                    "secure string of at least 32 characters in production environments."
                )

            # Enforce production database configuration
            if (
                not self.DATABASE_URL
                or "localhost" in self.DATABASE_URL
                or "127.0.0.1" in self.DATABASE_URL
                or self.DATABASE_URL.startswith("sqlite")
            ):
                raise ValueError(
                    "Production configuration error: DATABASE_URL must point to a live "
                    "production PostgreSQL database, not localhost or SQLite."
                )

            # Enforce strict CORS origins
            if not self.ALLOWED_ORIGINS or "*" in self.ALLOWED_ORIGINS:
                raise ValueError(
                    "Production configuration error: ALLOWED_ORIGINS cannot be empty or "
                    "contain wildcards ('*') when credentialed authentication is enabled."
                )

        return self


    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

