from typing import List, Optional, Tuple, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy import func, select, or_, and_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.user import User, UserRole
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.application import Application, ApplicationStatus
from app.models.application_status_history import ApplicationStatusHistory
from app.models.profile import JobseekerProfile
from app.models.notification import NotificationType
from app.services.application_service import application_service
from app.services.notification_service import NotificationService
from app.services.profile_service import profile_service
from app.schemas.admin import (
    AdminDashboardStatsResponse,
    RecentUserItem,
    RecentJobItem,
    RecentInternshipItem,
    RecentApplicationItem,
    AdminRecentActivityResponse,
    AdminUserResponse,
    AdminUserDetailResponse,
    AdminCompanyResponse,
    AdminCompanyDetailResponse,
    AdminJobResponse,
    AdminInternshipResponse,
)
from app.schemas.company import CompanyResponse
from app.schemas.application import ApplicationResponse


class AdminService:
    # -------------------------------------------------------------------------
    # 1. Platform Overview & Dashboard Statistics
    # -------------------------------------------------------------------------
    @classmethod
    def get_dashboard_stats(cls, db: Session) -> AdminDashboardStatsResponse:
        """
        Calculates platform-wide aggregate counts efficiently via SQL queries.
        """
        # User aggregates
        total_users = db.execute(select(func.count(User.id))).scalar() or 0
        total_jobseekers = db.execute(
            select(func.count(User.id)).where(User.role == UserRole.JOB_SEEKER)
        ).scalar() or 0
        total_recruiters = db.execute(
            select(func.count(User.id)).where(User.role == UserRole.RECRUITER)
        ).scalar() or 0

        # Company aggregate
        total_companies = db.execute(select(func.count(Company.id))).scalar() or 0

        # Job aggregates
        total_jobs = db.execute(select(func.count(Job.id))).scalar() or 0
        active_jobs = db.execute(
            select(func.count(Job.id)).where(Job.is_active == True)
        ).scalar() or 0
        published_jobs = db.execute(
            select(func.count(Job.id)).where(Job.is_published == True)
        ).scalar() or 0

        # Internship aggregates
        total_internships = db.execute(select(func.count(Internship.id))).scalar() or 0
        active_internships = db.execute(
            select(func.count(Internship.id)).where(Internship.is_active == True)
        ).scalar() or 0
        published_internships = db.execute(
            select(func.count(Internship.id)).where(Internship.is_published == True)
        ).scalar() or 0

        # Application aggregates
        total_applications = db.execute(select(func.count(Application.id))).scalar() or 0

        # Application status counts using grouping
        status_counts_raw = db.execute(
            select(Application.status, func.count(Application.id)).group_by(Application.status)
        ).all()

        counts_map: Dict[str, int] = {}
        for row_status, count in status_counts_raw:
            val = row_status.value if hasattr(row_status, "value") else str(row_status)
            counts_map[val.upper()] = count

        submitted = counts_map.get("SUBMITTED", 0) + counts_map.get("APPLIED", 0)
        under_review = counts_map.get("UNDER_REVIEW", 0)
        shortlisted = counts_map.get("SHORTLISTED", 0)
        interview = counts_map.get("INTERVIEW", 0)
        accepted = counts_map.get("ACCEPTED", 0) + counts_map.get("SELECTED", 0)
        rejected = counts_map.get("REJECTED", 0)
        withdrawn = counts_map.get("WITHDRAWN", 0)

        return AdminDashboardStatsResponse(
            total_users=total_users,
            total_jobseekers=total_jobseekers,
            total_recruiters=total_recruiters,
            total_companies=total_companies,
            total_jobs=total_jobs,
            total_internships=total_internships,
            total_applications=total_applications,
            active_jobs=active_jobs,
            active_internships=active_internships,
            published_jobs=published_jobs,
            published_internships=published_internships,
            submitted_applications=submitted,
            under_review_applications=under_review,
            shortlisted_applications=shortlisted,
            interview_applications=interview,
            accepted_applications=accepted,
            rejected_applications=rejected,
            withdrawn_applications=withdrawn,
        )

    @classmethod
    def get_recent_activity(cls, db: Session) -> AdminRecentActivityResponse:
        """
        Retrieves recent activity across users, postings, and candidate applications (top 10 each).
        """
        # Recent 10 users
        recent_users_raw = (
            db.query(User)
            .order_by(User.created_at.desc(), User.id.desc())
            .limit(10)
            .all()
        )
        recent_users = [
            RecentUserItem(
                id=u.id,
                full_name=u.full_name,
                email=u.email,
                role=u.role.value if hasattr(u.role, "value") else str(u.role),
                is_active=u.is_active,
                created_at=u.created_at,
            )
            for u in recent_users_raw
        ]

        # Recent 10 jobs
        recent_jobs_raw = (
            db.query(Job)
            .options(joinedload(Job.company))
            .order_by(Job.created_at.desc(), Job.id.desc())
            .limit(10)
            .all()
        )
        recent_jobs = [
            RecentJobItem(
                id=j.id,
                title=j.title,
                company_id=j.company_id,
                company_name=j.company.name if j.company else "Unknown",
                is_active=j.is_active,
                is_published=j.is_published,
                created_at=j.created_at,
            )
            for j in recent_jobs_raw
        ]

        # Recent 10 internships
        recent_internships_raw = (
            db.query(Internship)
            .options(joinedload(Internship.company))
            .order_by(Internship.created_at.desc(), Internship.id.desc())
            .limit(10)
            .all()
        )
        recent_internships = [
            RecentInternshipItem(
                id=i.id,
                title=i.title,
                company_id=i.company_id,
                company_name=i.company.name if i.company else "Unknown",
                is_active=i.is_active,
                is_published=i.is_published,
                created_at=i.created_at,
            )
            for i in recent_internships_raw
        ]

        # Recent 10 applications
        recent_apps_raw = (
            db.query(Application)
            .options(
                joinedload(Application.user),
                joinedload(Application.job).joinedload(Job.company),
                joinedload(Application.internship).joinedload(Internship.company),
            )
            .order_by(Application.applied_at.desc(), Application.id.desc())
            .limit(10)
            .all()
        )
        recent_apps = []
        for app in recent_apps_raw:
            app_name = app.applicant_name_snapshot or (app.user.full_name if app.user else "Candidate")
            app_email = app.applicant_email_snapshot or (app.user.email if app.user else "")
            target_type = "JOB" if app.job_id else "INTERNSHIP"
            pos_title = app.job.title if app.job else (app.internship.title if app.internship else "Posting")
            comp_name = (
                (app.job.company.name if app.job and app.job.company else None)
                or (app.internship.company.name if app.internship and app.internship.company else None)
                or "Unknown"
            )
            recent_apps.append(
                RecentApplicationItem(
                    id=app.id,
                    applicant_name=app_name,
                    applicant_email=app_email,
                    posting_title=pos_title,
                    company_name=comp_name,
                    target_type=target_type,
                    status=app.status.value if hasattr(app.status, "value") else str(app.status),
                    applied_at=app.applied_at,
                )
            )

        return AdminRecentActivityResponse(
            users=recent_users,
            jobs=recent_jobs,
            internships=recent_internships,
            applications=recent_apps,
        )

    # -------------------------------------------------------------------------
    # 2. User Management
    # -------------------------------------------------------------------------
    @classmethod
    def list_users(
        cls,
        db: Session,
        search: Optional[str] = None,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[AdminUserResponse], int]:
        query = db.query(User).options(joinedload(User.company))

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            query = query.filter(
                or_(
                    func.lower(User.full_name).ilike(term),
                    func.lower(User.email).ilike(term),
                )
            )

        if role:
            query = query.filter(User.role == role)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        total = query.count()
        users = (
            query.order_by(User.created_at.desc(), User.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        formatted = [
            AdminUserResponse(
                id=u.id,
                full_name=u.full_name,
                email=u.email,
                role=u.role,
                phone=u.phone,
                profile_image=u.profile_image,
                is_active=u.is_active,
                is_verified=u.is_verified,
                company_id=u.company_id,
                company_name=u.company.name if u.company else None,
                created_at=u.created_at,
                updated_at=u.updated_at,
            )
            for u in users
        ]
        return formatted, total

    @classmethod
    def get_user_details(cls, db: Session, user_id: int) -> AdminUserDetailResponse:
        user = (
            db.query(User)
            .options(
                joinedload(User.company),
                selectinload(User.profile).selectinload(JobseekerProfile.skills),
                selectinload(User.profile).selectinload(JobseekerProfile.educations),
                selectinload(User.profile).selectinload(JobseekerProfile.experiences),
                selectinload(User.profile).selectinload(JobseekerProfile.projects),
                selectinload(User.profile).selectinload(JobseekerProfile.certifications),
            )
            .filter(User.id == user_id)
            .first()
        )
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found."
            )

        # Jobseeker context
        profile_res = None
        app_count = 0
        if user.role == UserRole.JOB_SEEKER:
            if user.profile:
                profile_res = profile_service.format_profile_response(user.profile, user)
            app_count = db.execute(
                select(func.count(Application.id)).where(Application.user_id == user.id)
            ).scalar() or 0

        # Recruiter context
        company_res = None
        posted_jobs = 0
        posted_interns = 0
        if user.role == UserRole.RECRUITER and user.company:
            company_res = CompanyResponse.model_validate(user.company)
            posted_jobs = db.execute(
                select(func.count(Job.id)).where(Job.company_id == user.company.id)
            ).scalar() or 0
            posted_interns = db.execute(
                select(func.count(Internship.id)).where(Internship.company_id == user.company.id)
            ).scalar() or 0

        return AdminUserDetailResponse(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            phone=user.phone,
            profile_image=user.profile_image,
            is_active=user.is_active,
            is_verified=user.is_verified,
            company_id=user.company_id,
            company_name=user.company.name if user.company else None,
            created_at=user.created_at,
            updated_at=user.updated_at,
            profile=profile_res,
            application_count=app_count,
            company=company_res,
            posted_jobs_count=posted_jobs,
            posted_internships_count=posted_interns,
        )

    @classmethod
    def update_user_status(
        cls,
        db: Session,
        target_user_id: int,
        is_active: bool,
        current_admin: User,
    ) -> User:
        if target_user_id == current_admin.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Administrators cannot deactivate their own account."
            )

        user = db.get(User, target_user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {target_user_id} not found."
            )

        user.is_active = is_active
        db.commit()
        db.refresh(user)

        # Phase 14: Security alert notification
        try:
            status_text = "activated" if is_active else "deactivated"
            NotificationService.create_notification(
                db=db,
                user_id=user.id,
                notification_type=NotificationType.SECURITY,
                title="Account Status Update",
                message=f"Your account has been {status_text} by an administrator.",
                related_entity_type="SECURITY",
                related_entity_id=user.id,
                recipient_user=user,
                force_security=True,
                email_template_name="security_alert",
                email_context={
                    "user_name": user.full_name,
                    "alert_message": f"Your CareerPulse account status was changed to: {status_text}.",
                },
            )
        except Exception:
            pass

        return user

    # -------------------------------------------------------------------------
    # 3. Company Management
    # -------------------------------------------------------------------------
    @classmethod
    def list_companies(
        cls,
        db: Session,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[AdminCompanyResponse], int]:
        query = db.query(Company)

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            query = query.filter(
                or_(
                    func.lower(Company.name).ilike(term),
                    func.lower(Company.industry).ilike(term),
                    func.lower(Company.location).ilike(term),
                )
            )

        if is_active is not None:
            query = query.filter(Company.is_active == is_active)

        total = query.count()
        companies = (
            query.order_by(Company.created_at.desc(), Company.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        results: List[AdminCompanyResponse] = []
        for c in companies:
            recruiter_count = db.execute(
                select(func.count(User.id)).where(User.company_id == c.id)
            ).scalar() or 0
            job_count = db.execute(
                select(func.count(Job.id)).where(Job.company_id == c.id)
            ).scalar() or 0
            internship_count = db.execute(
                select(func.count(Internship.id)).where(Internship.company_id == c.id)
            ).scalar() or 0

            results.append(
                AdminCompanyResponse(
                    id=c.id,
                    name=c.name,
                    industry=c.industry,
                    location=c.location,
                    website=c.website,
                    company_size=c.company_size,
                    founded_year=c.founded_year,
                    is_active=c.is_active,
                    recruiter_count=recruiter_count,
                    job_count=job_count,
                    internship_count=internship_count,
                    created_at=c.created_at,
                )
            )
        return results, total

    @classmethod
    def get_company_details(cls, db: Session, company_id: int) -> AdminCompanyDetailResponse:
        company = (
            db.query(Company)
            .options(joinedload(Company.recruiters))
            .filter(Company.id == company_id)
            .first()
        )
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Company with id {company_id} not found."
            )

        job_count = db.execute(
            select(func.count(Job.id)).where(Job.company_id == company.id)
        ).scalar() or 0
        internship_count = db.execute(
            select(func.count(Internship.id)).where(Internship.company_id == company.id)
        ).scalar() or 0
        app_count = db.execute(
            select(func.count(Application.id))
            .outerjoin(Job, Application.job_id == Job.id)
            .outerjoin(Internship, Application.internship_id == Internship.id)
            .where(
                or_(
                    Job.company_id == company.id,
                    Internship.company_id == company.id,
                )
            )
        ).scalar() or 0

        recruiters_res = [
            AdminUserResponse(
                id=r.id,
                full_name=r.full_name,
                email=r.email,
                role=r.role,
                phone=r.phone,
                profile_image=r.profile_image,
                is_active=r.is_active,
                is_verified=r.is_verified,
                company_id=r.company_id,
                company_name=company.name,
                created_at=r.created_at,
                updated_at=r.updated_at,
            )
            for r in company.recruiters
        ]

        return AdminCompanyDetailResponse(
            id=company.id,
            name=company.name,
            legal_name=company.legal_name,
            description=company.description,
            industry=company.industry,
            company_size=company.company_size,
            founded_year=company.founded_year,
            website=company.website,
            email=company.email,
            phone=company.phone,
            location=company.location,
            city=company.city,
            state=company.state,
            country=company.country,
            logo_url=company.logo_url,
            linkedin_url=company.linkedin_url,
            github_url=company.github_url,
            twitter_url=company.twitter_url,
            is_active=company.is_active,
            created_at=company.created_at,
            updated_at=company.updated_at,
            recruiter_count=len(company.recruiters),
            job_count=job_count,
            internship_count=internship_count,
            application_count=app_count,
            recruiters=recruiters_res,
        )

    @classmethod
    def update_company_status(cls, db: Session, company_id: int, is_active: bool) -> Company:
        company = db.get(Company, company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Company with id {company_id} not found."
            )
        company.is_active = is_active
        db.commit()
        db.refresh(company)
        return company

    # -------------------------------------------------------------------------
    # 4. Job Management & Moderation
    # -------------------------------------------------------------------------
    @classmethod
    def list_jobs(
        cls,
        db: Session,
        search: Optional[str] = None,
        company_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
        employment_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[AdminJobResponse], int]:
        query = db.query(Job).options(joinedload(Job.company))

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            query = query.filter(
                or_(
                    func.lower(Job.title).ilike(term),
                    func.lower(Job.location).ilike(term),
                )
            )

        if company_id:
            query = query.filter(Job.company_id == company_id)

        if is_active is not None:
            query = query.filter(Job.is_active == is_active)

        if is_published is not None:
            query = query.filter(Job.is_published == is_published)

        if employment_type and employment_type.strip():
            query = query.filter(Job.employment_type == employment_type.strip().upper())

        total = query.count()
        jobs = (
            query.order_by(Job.created_at.desc(), Job.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        results: List[AdminJobResponse] = []
        for j in jobs:
            app_count = db.execute(
                select(func.count(Application.id)).where(Application.job_id == j.id)
            ).scalar() or 0

            results.append(
                AdminJobResponse(
                    id=j.id,
                    company_id=j.company_id,
                    company_name=j.company.name if j.company else "Unknown",
                    title=j.title,
                    location=j.location,
                    employment_type=j.employment_type,
                    experience_level=j.experience_level,
                    salary_min=float(j.salary_min) if j.salary_min is not None else None,
                    salary_max=float(j.salary_max) if j.salary_max is not None else None,
                    salary_currency=j.salary_currency,
                    is_active=j.is_active,
                    is_published=j.is_published,
                    application_count=app_count,
                    created_at=j.created_at,
                    updated_at=j.updated_at,
                )
            )
        return results, total

    @classmethod
    def get_job_details(cls, db: Session, job_id: int) -> Tuple[Job, int]:
        job = (
            db.query(Job)
            .options(joinedload(Job.company))
            .filter(Job.id == job_id)
            .first()
        )
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job opening with id {job_id} not found."
            )
        app_count = db.execute(
            select(func.count(Application.id)).where(Application.job_id == job.id)
        ).scalar() or 0
        return job, app_count

    @classmethod
    def moderate_job(
        cls,
        db: Session,
        job_id: int,
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
    ) -> Job:
        job = db.get(Job, job_id)
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job with id {job_id} not found."
            )
        if is_active is not None:
            job.is_active = is_active
        if is_published is not None:
            job.is_published = is_published

        db.commit()
        db.refresh(job)
        return job

    # -------------------------------------------------------------------------
    # 5. Internship Management & Moderation
    # -------------------------------------------------------------------------
    @classmethod
    def list_internships(
        cls,
        db: Session,
        search: Optional[str] = None,
        company_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
        internship_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[AdminInternshipResponse], int]:
        query = db.query(Internship).options(joinedload(Internship.company))

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            query = query.filter(
                or_(
                    func.lower(Internship.title).ilike(term),
                    func.lower(Internship.location).ilike(term),
                )
            )

        if company_id:
            query = query.filter(Internship.company_id == company_id)

        if is_active is not None:
            query = query.filter(Internship.is_active == is_active)

        if is_published is not None:
            query = query.filter(Internship.is_published == is_published)

        if internship_type and internship_type.strip():
            query = query.filter(Internship.internship_type == internship_type.strip().upper())

        total = query.count()
        internships = (
            query.order_by(Internship.created_at.desc(), Internship.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        results: List[AdminInternshipResponse] = []
        for i in internships:
            app_count = db.execute(
                select(func.count(Application.id)).where(Application.internship_id == i.id)
            ).scalar() or 0

            results.append(
                AdminInternshipResponse(
                    id=i.id,
                    company_id=i.company_id,
                    company_name=i.company.name if i.company else "Unknown",
                    title=i.title,
                    location=i.location,
                    duration=i.duration,
                    stipend=i.stipend,
                    internship_type=i.internship_type,
                    is_active=i.is_active,
                    is_published=i.is_published,
                    application_count=app_count,
                    created_at=i.created_at,
                    updated_at=i.updated_at,
                )
            )
        return results, total

    @classmethod
    def get_internship_details(cls, db: Session, internship_id: int) -> Tuple[Internship, int]:
        internship = (
            db.query(Internship)
            .options(joinedload(Internship.company))
            .filter(Internship.id == internship_id)
            .first()
        )
        if not internship:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Internship opening with id {internship_id} not found."
            )
        app_count = db.execute(
            select(func.count(Application.id)).where(Application.internship_id == internship.id)
        ).scalar() or 0
        return internship, app_count

    @classmethod
    def moderate_internship(
        cls,
        db: Session,
        internship_id: int,
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
    ) -> Internship:
        internship = db.get(Internship, internship_id)
        if not internship:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Internship with id {internship_id} not found."
            )
        if is_active is not None:
            internship.is_active = is_active
        if is_published is not None:
            internship.is_published = is_published

        db.commit()
        db.refresh(internship)
        return internship

    # -------------------------------------------------------------------------
    # 6. Global Application Oversight
    # -------------------------------------------------------------------------
    @classmethod
    def list_applications(
        cls,
        db: Session,
        search: Optional[str] = None,
        status_filter: Optional[ApplicationStatus] = None,
        company_id: Optional[int] = None,
        job_id: Optional[int] = None,
        internship_id: Optional[int] = None,
        application_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[ApplicationResponse], int]:
        query = (
            db.query(Application)
            .outerjoin(Job, Application.job_id == Job.id)
            .outerjoin(Internship, Application.internship_id == Internship.id)
            .options(
                joinedload(Application.user),
                joinedload(Application.job).joinedload(Job.company),
                joinedload(Application.internship).joinedload(Internship.company),
                joinedload(Application.resume),
                selectinload(Application.status_history).joinedload(ApplicationStatusHistory.user),
            )
        )

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            query = query.join(User, Application.user_id == User.id).filter(
                or_(
                    func.lower(User.full_name).ilike(term),
                    func.lower(User.email).ilike(term),
                    func.lower(Application.applicant_name_snapshot).ilike(term),
                    func.lower(Application.applicant_email_snapshot).ilike(term),
                )
            )

        if status_filter:
            query = query.filter(Application.status == status_filter)

        if company_id:
            query = query.filter(
                or_(
                    Job.company_id == company_id,
                    Internship.company_id == company_id,
                )
            )

        if job_id:
            query = query.filter(Application.job_id == job_id)

        if internship_id:
            query = query.filter(Application.internship_id == internship_id)

        if application_type:
            atype = application_type.strip().upper()
            if atype == "JOB":
                query = query.filter(Application.job_id.isnot(None))
            elif atype == "INTERNSHIP":
                query = query.filter(Application.internship_id.isnot(None))

        total = query.count()
        apps = (
            query.order_by(Application.applied_at.desc(), Application.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        formatted = [
            application_service.format_application_response(a, include_history=False)
            for a in apps
        ]
        return formatted, total

    @classmethod
    def get_application_details(cls, db: Session, application_id: int) -> ApplicationResponse:
        app = (
            db.query(Application)
            .options(
                joinedload(Application.user),
                joinedload(Application.job).joinedload(Job.company),
                joinedload(Application.internship).joinedload(Internship.company),
                joinedload(Application.resume),
                selectinload(Application.status_history).joinedload(ApplicationStatusHistory.user),
            )
            .filter(Application.id == application_id)
            .first()
        )
        if not app:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Application with id {application_id} not found."
            )
        return application_service.format_application_response(app, include_history=True)


admin_service = AdminService()
