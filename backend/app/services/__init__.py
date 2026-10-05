from app.services.user_service import user_service, UserService
from app.services.company_service import company_service, CompanyService
from app.services.job_service import job_service, JobService
from app.services.internship_service import internship_service, InternshipService
from app.services.application_service import application_service, ApplicationService
from app.services.resume_service import resume_service, ResumeService
from app.services.storage_service import local_storage_service, LocalStorageService

__all__ = [
    "user_service",
    "UserService",
    "company_service",
    "CompanyService",
    "job_service",
    "JobService",
    "internship_service",
    "InternshipService",
    "application_service",
    "ApplicationService",
    "resume_service",
    "ResumeService",
    "local_storage_service",
    "LocalStorageService",
]
