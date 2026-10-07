from datetime import datetime, timezone
from typing import List, Optional, Tuple
from fastapi import BackgroundTasks, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload, selectinload
from app.models.application import Application, ApplicationStatus, VALID_STATUS_TRANSITIONS
from app.models.application_status_history import ApplicationStatusHistory
from app.models.company import Company
from app.models.job import Job
from app.models.internship import Internship
from app.models.notification import NotificationType
from app.models.resume import Resume
from app.models.user import User, UserRole
from app.services.notification_service import NotificationService
from app.schemas.application import (
    JobApplicationCreate,
    InternshipApplicationCreate,
    ApplicationResponse,
    ApplicationListItem,
    ApplicantSummary,
    PostingSummary,
    StatusHistoryItem,
)
from app.schemas.resume import ResumeSummary


class ApplicationService:
    @staticmethod
    def _ensure_tz_aware(dt: Optional[datetime]) -> Optional[datetime]:
        if dt is None:
            return None
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt

    @classmethod
    def apply_to_job(
        cls,
        db: Session,
        job_id: int,
        user: User,
        payload: JobApplicationCreate,
        background_tasks: Optional[BackgroundTasks] = None,
    ) -> Application:
        """Submit a candidate application for an active, published job."""
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers can apply for jobs."
            )

        job = (
            db.query(Job)
            .options(joinedload(Job.company))
            .filter(Job.id == job_id)
            .first()
        )
        if not job or not job.is_active or not job.is_published:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job posting not found or is not publicly accepting applications."
            )

        # Application deadline check
        if job.application_deadline:
            now = datetime.now(timezone.utc)
            deadline = cls._ensure_tz_aware(job.application_deadline)
            if now > deadline:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Application deadline for this position has passed."
                )

        # Duplicate check
        existing = (
            db.query(Application)
            .filter(
                Application.user_id == user.id,
                Application.job_id == job_id
            )
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You have already submitted an application for this position."
            )

        # Verify candidate owns selected resume
        if payload.resume_id is not None:
            resume = (
                db.query(Resume)
                .filter(Resume.id == payload.resume_id, Resume.user_id == user.id)
                .first()
            )
            if not resume:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected resume does not exist or does not belong to your account."
                )

        cover_letter = payload.cover_letter.strip() if payload.cover_letter else None

        application = Application(
            user_id=user.id,
            job_id=job.id,
            internship_id=None,
            resume_id=payload.resume_id,
            status=ApplicationStatus.SUBMITTED,
            cover_letter=cover_letter,
            applicant_name_snapshot=user.full_name,
            applicant_email_snapshot=user.email,
        )
        db.add(application)
        db.flush()

        # Phase 11: Create initial status history audit record
        initial_history = ApplicationStatusHistory(
            application_id=application.id,
            old_status=None,
            new_status=ApplicationStatus.SUBMITTED,
            changed_by_id=user.id,
            comment="Application submitted by candidate.",
        )
        db.add(initial_history)
        db.commit()
        db.refresh(application)

        # Phase 14: Event-driven notifications and email dispatch
        try:
            company_name = job.company.name if job.company else "the company"
            # 1. Candidate confirmation
            NotificationService.create_notification(
                db=db,
                user_id=user.id,
                notification_type=NotificationType.APPLICATION_SUBMITTED,
                title="Application Submitted",
                message=f"Your application for '{job.title}' at {company_name} was submitted successfully.",
                related_entity_type="APPLICATION",
                related_entity_id=application.id,
                background_tasks=background_tasks,
                recipient_user=user,
                email_template_name="application_submitted",
                email_context={
                    "user_name": user.full_name,
                    "posting_title": job.title,
                    "company_name": company_name,
                },
            )

            # 2. Company recruiters notification
            if job.company_id:
                recruiters = (
                    db.query(User)
                    .filter(User.company_id == job.company_id, User.is_active == True)
                    .all()
                )
                for recruiter in recruiters:
                    NotificationService.create_notification(
                        db=db,
                        user_id=recruiter.id,
                        notification_type=NotificationType.NEW_APPLICATION_RECEIVED,
                        title="New Application Received",
                        message=f"{user.full_name} applied for {job.title}.",
                        related_entity_type="APPLICATION",
                        related_entity_id=application.id,
                        background_tasks=background_tasks,
                        recipient_user=recruiter,
                        email_template_name="new_application_received",
                        email_context={
                            "user_name": recruiter.full_name,
                            "candidate_name": user.full_name,
                            "posting_title": job.title,
                        },
                    )
        except Exception:
            pass

        return application

    @classmethod
    def apply_to_internship(
        cls,
        db: Session,
        internship_id: int,
        user: User,
        payload: InternshipApplicationCreate,
        background_tasks: Optional[BackgroundTasks] = None,
    ) -> Application:
        """Submit a candidate application for an active, published internship."""
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers can apply for internships."
            )

        internship = (
            db.query(Internship)
            .options(joinedload(Internship.company))
            .filter(Internship.id == internship_id)
            .first()
        )
        if not internship or not internship.is_active or not internship.is_published:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Internship posting not found or is not publicly accepting applications."
            )

        # Application deadline check
        if internship.application_deadline:
            now = datetime.now(timezone.utc)
            deadline = cls._ensure_tz_aware(internship.application_deadline)
            if now > deadline:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Application deadline for this internship has passed."
                )

        # Duplicate check
        existing = (
            db.query(Application)
            .filter(
                Application.user_id == user.id,
                Application.internship_id == internship_id
            )
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You have already submitted an application for this internship."
            )

        # Verify candidate owns selected resume
        if payload.resume_id is not None:
            resume = (
                db.query(Resume)
                .filter(Resume.id == payload.resume_id, Resume.user_id == user.id)
                .first()
            )
            if not resume:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected resume does not exist or does not belong to your account."
                )

        cover_letter = payload.cover_letter.strip() if payload.cover_letter else None

        application = Application(
            user_id=user.id,
            job_id=None,
            internship_id=internship.id,
            resume_id=payload.resume_id,
            status=ApplicationStatus.SUBMITTED,
            cover_letter=cover_letter,
            applicant_name_snapshot=user.full_name,
            applicant_email_snapshot=user.email,
        )
        db.add(application)
        db.flush()

        # Phase 11: Create initial status history audit record
        initial_history = ApplicationStatusHistory(
            application_id=application.id,
            old_status=None,
            new_status=ApplicationStatus.SUBMITTED,
            changed_by_id=user.id,
            comment="Application submitted by candidate.",
        )
        db.add(initial_history)
        db.commit()
        db.refresh(application)

        # Phase 14: Event-driven notifications and email dispatch
        try:
            company_name = internship.company.name if internship.company else "the company"
            # 1. Candidate confirmation
            NotificationService.create_notification(
                db=db,
                user_id=user.id,
                notification_type=NotificationType.APPLICATION_SUBMITTED,
                title="Application Submitted",
                message=f"Your application for '{internship.title}' at {company_name} was submitted successfully.",
                related_entity_type="APPLICATION",
                related_entity_id=application.id,
                background_tasks=background_tasks,
                recipient_user=user,
                email_template_name="application_submitted",
                email_context={
                    "user_name": user.full_name,
                    "posting_title": internship.title,
                    "company_name": company_name,
                },
            )

            # 2. Company recruiters notification
            if internship.company_id:
                recruiters = (
                    db.query(User)
                    .filter(User.company_id == internship.company_id, User.is_active == True)
                    .all()
                )
                for recruiter in recruiters:
                    NotificationService.create_notification(
                        db=db,
                        user_id=recruiter.id,
                        notification_type=NotificationType.NEW_APPLICATION_RECEIVED,
                        title="New Application Received",
                        message=f"{user.full_name} applied for {internship.title}.",
                        related_entity_type="APPLICATION",
                        related_entity_id=application.id,
                        background_tasks=background_tasks,
                        recipient_user=recruiter,
                        email_template_name="new_application_received",
                        email_context={
                            "user_name": recruiter.full_name,
                            "candidate_name": user.full_name,
                            "posting_title": internship.title,
                        },
                    )
        except Exception:
            pass

        return application

    @classmethod
    def get_my_applications(
        cls,
        db: Session,
        user: User,
        status_filter: Optional[ApplicationStatus] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Application], int]:
        """Fetch current jobseeker's submitted applications."""
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers have personal candidate applications."
            )

        query = (
            db.query(Application)
            .options(
                joinedload(Application.user),
                joinedload(Application.job).joinedload(Job.company),
                joinedload(Application.internship).joinedload(Internship.company),
                joinedload(Application.resume),
            )
            .filter(Application.user_id == user.id)
        )

        if status_filter:
            query = query.filter(Application.status == status_filter)

        total = query.count()
        items = (
            query.order_by(Application.applied_at.desc(), Application.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    @classmethod
    def get_application_by_id(
        cls,
        db: Session,
        application_id: int,
        user: User,
    ) -> Application:
        """Fetch application by ID with strict ownership authorization."""
        application = (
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
        if not application:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application not found."
            )

        # Authorization check
        if user.role == UserRole.JOB_SEEKER:
            if application.user_id != user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view another user's application."
                )
        elif user.role == UserRole.RECRUITER:
            if not user.company_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Recruiter is not associated with any company."
                )
            posting_company_id = (
                application.job.company_id
                if application.job
                else (application.internship.company_id if application.internship else None)
            )
            if posting_company_id != user.company_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view applications for another company."
                )
        elif user.role == UserRole.ADMIN:
            pass  # Admin has global read access
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized access."
            )

        return application

    @classmethod
    def withdraw_application(
        cls,
        db: Session,
        application_id: int,
        user: User,
        reason: Optional[str] = None,
        background_tasks: Optional[BackgroundTasks] = None,
    ) -> Application:
        """Allow a candidate to withdraw their own active application."""
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers can withdraw applications."
            )

        application = (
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
        if not application:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application not found."
            )

        if application.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot withdraw an application belonging to another candidate."
            )

        if application.status == ApplicationStatus.WITHDRAWN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Application has already been withdrawn."
            )

        terminal_statuses = {
            ApplicationStatus.ACCEPTED,
            ApplicationStatus.SELECTED,
            ApplicationStatus.REJECTED,
        }
        if application.status in terminal_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot withdraw an application that has already been finalized ({application.status.value})."
            )

        clean_reason = reason.strip() if reason and reason.strip() else None
        old_status = application.status
        application.status = ApplicationStatus.WITHDRAWN
        application.withdrawn_at = datetime.now(timezone.utc)
        application.updated_at = datetime.now(timezone.utc)

        history = ApplicationStatusHistory(
            application_id=application.id,
            old_status=old_status,
            new_status=ApplicationStatus.WITHDRAWN,
            changed_by_id=user.id,
            comment=clean_reason or "Application withdrawn by candidate.",
        )
        db.add(history)
        db.commit()
        db.refresh(application)

        # Phase 14: Withdrawal notifications
        try:
            posting_title = (
                application.job.title if application.job
                else (application.internship.title if application.internship else "the position")
            )
            company_name = (
                application.job.company.name if application.job and application.job.company
                else (application.internship.company.name if application.internship and application.internship.company else "the company")
            )
            # 1. Candidate confirmation
            NotificationService.create_notification(
                db=db,
                user_id=user.id,
                notification_type=NotificationType.APPLICATION_WITHDRAWN,
                title="Application Withdrawn",
                message=f"You have withdrawn your application for '{posting_title}' at {company_name}.",
                related_entity_type="APPLICATION",
                related_entity_id=application.id,
                background_tasks=background_tasks,
                recipient_user=user,
                email_template_name="application_withdrawn",
                email_context={
                    "user_name": user.full_name,
                    "posting_title": posting_title,
                    "company_name": company_name,
                    "is_recruiter": False,
                },
            )

            # 2. Company recruiters
            company_id = (
                application.job.company_id if application.job
                else (application.internship.company_id if application.internship else None)
            )
            if company_id:
                recruiters = (
                    db.query(User)
                    .filter(User.company_id == company_id, User.is_active == True)
                    .all()
                )
                for recruiter in recruiters:
                    NotificationService.create_notification(
                        db=db,
                        user_id=recruiter.id,
                        notification_type=NotificationType.APPLICATION_WITHDRAWN,
                        title="Application Withdrawn",
                        message=f"{user.full_name} has withdrawn their application for '{posting_title}'.",
                        related_entity_type="APPLICATION",
                        related_entity_id=application.id,
                        background_tasks=background_tasks,
                        recipient_user=recruiter,
                        email_template_name="application_withdrawn",
                        email_context={
                            "user_name": recruiter.full_name,
                            "candidate_name": user.full_name,
                            "posting_title": posting_title,
                            "is_recruiter": True,
                        },
                    )
        except Exception:
            pass

        return application

    @classmethod
    def get_company_applications(
        cls,
        db: Session,
        user: User,
        status_filter: Optional[ApplicationStatus] = None,
        job_id: Optional[int] = None,
        internship_id: Optional[int] = None,
        application_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Application], int]:
        """Fetch applications for postings owned by the recruiter's company (or global for admin)."""
        if user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only recruiters and administrators can access company applications."
            )

        query = (
            db.query(Application)
            .outerjoin(Job, Application.job_id == Job.id)
            .outerjoin(Internship, Application.internship_id == Internship.id)
            .options(
                joinedload(Application.user),
                joinedload(Application.job).joinedload(Job.company),
                joinedload(Application.internship).joinedload(Internship.company),
                joinedload(Application.resume),
            )
        )

        if user.role == UserRole.RECRUITER:
            if not user.company_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Recruiter is not associated with any company."
                )
            query = query.filter(
                or_(
                    Job.company_id == user.company_id,
                    Internship.company_id == user.company_id,
                )
            )

        if status_filter:
            query = query.filter(Application.status == status_filter)

        if job_id:
            query = query.filter(Application.job_id == job_id)

        if internship_id:
            query = query.filter(Application.internship_id == internship_id)

        if application_type:
            app_type_clean = application_type.upper().strip()
            if app_type_clean == "JOB":
                query = query.filter(Application.job_id.isnot(None))
            elif app_type_clean == "INTERNSHIP":
                query = query.filter(Application.internship_id.isnot(None))

        total = query.count()
        items = (
            query.order_by(Application.applied_at.desc(), Application.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    @classmethod
    def update_application_status(
        cls,
        db: Session,
        application_id: int,
        new_status: ApplicationStatus,
        user: User,
        comment: Optional[str] = None,
        background_tasks: Optional[BackgroundTasks] = None,
    ) -> Application:
        """Update an application status with role, company ownership, state transition, and audit history."""
        if user.role not in [UserRole.RECRUITER, UserRole.ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only recruiters and administrators can update application status."
            )

        application = (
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
        if not application:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application not found."
            )

        if user.role == UserRole.RECRUITER:
            if not user.company_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Recruiter is not associated with any company."
                )
            posting_company_id = (
                application.job.company_id
                if application.job
                else (application.internship.company_id if application.internship else None)
            )
            if posting_company_id != user.company_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to update applications for another company."
                )

        # Candidate withdrawal is candidate-controlled
        if new_status == ApplicationStatus.WITHDRAWN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only the candidate can withdraw their application."
            )

        # Transition validation
        current_status = application.status
        if current_status == ApplicationStatus.WITHDRAWN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change status of a withdrawn application."
            )

        if new_status == current_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Application is already in {current_status.value} status."
            )

        allowed_next = VALID_STATUS_TRANSITIONS.get(current_status, set())
        if new_status not in allowed_next:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status transition from {current_status.value} to {new_status.value}."
            )

        clean_comment = comment.strip() if comment and comment.strip() else None
        old_status = current_status
        application.status = new_status
        application.updated_at = datetime.now(timezone.utc)

        history = ApplicationStatusHistory(
            application_id=application.id,
            old_status=old_status,
            new_status=new_status,
            changed_by_id=user.id,
            comment=clean_comment,
        )
        db.add(history)
        db.commit()
        db.refresh(application)

        # Phase 14: Candidate notification on status update
        try:
            posting_title = (
                application.job.title if application.job
                else (application.internship.title if application.internship else "your application")
            )
            company_name = (
                application.job.company.name if application.job and application.job.company
                else (application.internship.company.name if application.internship and application.internship.company else "the employer")
            )
            candidate = application.user or db.query(User).filter(User.id == application.user_id).first()
            if candidate:
                NotificationService.create_notification(
                    db=db,
                    user_id=candidate.id,
                    notification_type=NotificationType.APPLICATION_STATUS_CHANGED,
                    title="Application Status Updated",
                    message=f"Your application for '{posting_title}' at {company_name} has been updated to {new_status.value}.",
                    related_entity_type="APPLICATION",
                    related_entity_id=application.id,
                    background_tasks=background_tasks,
                    recipient_user=candidate,
                    email_template_name="application_status_changed",
                    email_context={
                        "user_name": candidate.full_name,
                        "posting_title": posting_title,
                        "company_name": company_name,
                        "new_status": new_status.value,
                        "comment": clean_comment,
                    },
                )
        except Exception:
            pass

        return application

    @classmethod
    def get_application_resume_response(
        cls,
        db: Session,
        application_id: int,
        user: User,
    ) -> FileResponse:
        """
        Secure application-scoped resume download endpoint.
        Allows download only if:
        1. Current user is candidate owner of application, OR
        2. Current user is recruiter whose company owns the posting, OR
        3. Current user is admin.
        """
        from app.services.resume_service import resume_service

        app = cls.get_application_by_id(db, application_id, user)
        if not app.resume_id or not app.resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No resume was attached to this application."
            )

        return resume_service.get_download_response(app.resume)

    @classmethod
    def check_user_application(
        cls,
        db: Session,
        user: User,
        job_id: Optional[int] = None,
        internship_id: Optional[int] = None,
    ) -> Optional[Application]:
        """Check if user has already applied to a specific job or internship."""
        query = db.query(Application).filter(Application.user_id == user.id)
        if job_id is not None:
            query = query.filter(Application.job_id == job_id)
        elif internship_id is not None:
            query = query.filter(Application.internship_id == internship_id)
        else:
            return None
        return query.first()

    @classmethod
    def get_application_history(
        cls,
        db: Session,
        application_id: int,
        user: User,
    ) -> List[ApplicationStatusHistory]:
        """
        Retrieve append-only status change audit history for an application.
        Authorization:
        - Jobseeker: can only view history for their own application.
        - Recruiter: can only view history for applications belonging to their company.
        - Admin: global read access.
        """
        app = cls.get_application_by_id(db, application_id, user)
        history = (
            db.query(ApplicationStatusHistory)
            .options(joinedload(ApplicationStatusHistory.user))
            .filter(ApplicationStatusHistory.application_id == app.id)
            .order_by(ApplicationStatusHistory.changed_at.asc(), ApplicationStatusHistory.id.asc())
            .all()
        )
        return history

    @classmethod
    def format_status_history_item(cls, history: ApplicationStatusHistory) -> StatusHistoryItem:
        """Format an ApplicationStatusHistory model instance into a safe StatusHistoryItem schema."""
        changed_by_name = history.user.full_name if history.user else None
        changed_by_role = history.user.role.value if history.user else None
        return StatusHistoryItem(
            id=history.id,
            application_id=history.application_id,
            old_status=history.old_status,
            new_status=history.new_status,
            changed_by=history.changed_by_id,
            changed_by_id=history.changed_by_id,
            changed_by_name=changed_by_name,
            changed_by_role=changed_by_role,
            changed_at=history.changed_at,
            comment=history.comment,
        )

    @classmethod
    def format_application_response(cls, app: Application, include_history: bool = False) -> ApplicationResponse:
        """Format Application model into enriched ApplicationResponse schema."""
        applicant_summary = None
        if app.user:
            applicant_summary = ApplicantSummary(
                id=app.user.id,
                full_name=app.applicant_name_snapshot or app.user.full_name,
                email=app.applicant_email_snapshot or app.user.email,
                phone=app.user.phone,
                profile_image=app.user.profile_image,
            )
        elif app.applicant_name_snapshot and app.applicant_email_snapshot:
            applicant_summary = ApplicantSummary(
                id=app.user_id,
                full_name=app.applicant_name_snapshot,
                email=app.applicant_email_snapshot,
            )

        posting_summary = None
        if app.job:
            posting_summary = PostingSummary(
                id=app.job.id,
                title=app.job.title,
                company_id=app.job.company_id,
                company_name=app.job.company.name if app.job.company else None,
                location=app.job.location,
                employment_type=app.job.employment_type.value if hasattr(app.job.employment_type, "value") else str(app.job.employment_type),
                application_type="JOB",
            )
        elif app.internship:
            posting_summary = PostingSummary(
                id=app.internship.id,
                title=app.internship.title,
                company_id=app.internship.company_id,
                company_name=app.internship.company.name if app.internship.company else None,
                location=app.internship.location,
                internship_type=app.internship.internship_type.value if hasattr(app.internship.internship_type, "value") else str(app.internship.internship_type),
                application_type="INTERNSHIP",
            )

        resume_summary = None
        resume_filename = None
        resume_type = None
        resume_size = None
        if app.resume:
            resume_summary = ResumeSummary(
                id=app.resume.id,
                original_filename=app.resume.original_filename,
                file_size=app.resume.file_size or 0,
                mime_type=app.resume.mime_type or "application/pdf",
                file_extension=app.resume.file_extension or ".pdf",
                is_default=app.resume.is_default,
                created_at=app.resume.uploaded_at,
            )
            resume_filename = app.resume.original_filename
            resume_type = app.resume.mime_type
            resume_size = app.resume.file_size

        latest_status_change = None
        status_history_items = None
        if hasattr(app, "status_history") and app.status_history:
            latest = app.status_history[-1]
            latest_status_change = cls.format_status_history_item(latest)
            if include_history:
                status_history_items = [cls.format_status_history_item(h) for h in app.status_history]

        return ApplicationResponse(
            id=app.id,
            user_id=app.user_id,
            job_id=app.job_id,
            internship_id=app.internship_id,
            resume_id=app.resume_id,
            resume=resume_summary,
            resume_filename=resume_filename,
            resume_type=resume_type,
            resume_size=resume_size,
            status=app.status,
            cover_letter=app.cover_letter,
            applicant_name_snapshot=app.applicant_name_snapshot,
            applicant_email_snapshot=app.applicant_email_snapshot,
            applied_at=app.applied_at,
            created_at=app.applied_at,
            updated_at=app.updated_at,
            withdrawn_at=app.withdrawn_at,
            applicant=applicant_summary,
            posting=posting_summary,
            latest_status_change=latest_status_change,
            status_history=status_history_items,
        )

    @classmethod
    def format_application_list_item(cls, app: Application) -> ApplicationListItem:
        """Format Application model into simplified ApplicationListItem schema."""
        target_type = "JOB" if app.job_id else "INTERNSHIP"
        posting_id = app.job_id or app.internship_id or 0
        posting_title = ""
        company_id = 0
        company_name = ""

        if app.job:
            posting_title = app.job.title
            company_id = app.job.company_id
            if app.job.company:
                company_name = app.job.company.name
        elif app.internship:
            posting_title = app.internship.title
            company_id = app.internship.company_id
            if app.internship.company:
                company_name = app.internship.company.name

        applicant_name = app.applicant_name_snapshot or (app.user.full_name if app.user else "Candidate")
        applicant_email = app.applicant_email_snapshot or (app.user.email if app.user else "")

        return ApplicationListItem(
            id=app.id,
            target_type=target_type,
            posting_id=posting_id,
            posting_title=posting_title,
            company_id=company_id,
            company_name=company_name,
            applicant_name=applicant_name,
            applicant_email=applicant_email,
            status=app.status,
            applied_at=app.applied_at,
            created_at=app.applied_at,
            updated_at=app.updated_at,
            withdrawn_at=app.withdrawn_at,
        )


application_service = ApplicationService()
