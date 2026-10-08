import os
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Job & Internship Portal API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Production-ready backend API for Job & Internship Portal"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    
    # Server Binding
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS
    ALLOWED_ORIGINS: Union[str, List[str]] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]
    
    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/job_portal"
    SECRET_KEY: str = "temporary-development-secret-key-replace-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Resume & Storage Configuration (Phase 10)
    RESUME_STORAGE_PATH: str = "storage/resumes"
    MAX_RESUME_SIZE_MB: int = 5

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
        if isinstance(v, str) and v.startswith("postgresql://"):
            return v.replace("postgresql://", "postgresql+psycopg2://", 1)
        return v

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
