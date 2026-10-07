from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import String, case, cast, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.company import Company
from app.models.job import Job
from app.models.notification import NotificationType
from app.models.user import User
from app.schemas.job import JobCreate, JobUpdate
from app.services.notification_service import NotificationService


class JobService:
    @staticmethod
    def get_by_id(db: Session, job_id: int) -> Optional[Job]:
        stmt = (
            select(Job)
            .options(joinedload(Job.company))
            .where(Job.id == job_id)
        )
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_multi(
        db: Session,
        q: Optional[str] = None,
        location: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        company_id: Optional[int] = None,
        company_name: Optional[str] = None,
        salary_min: Optional[float] = None,
        salary_max: Optional[float] = None,
        skills: Optional[str] = None,
        sort_by: Optional[str] = "newest",
        sort_order: Optional[str] = "desc",
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Job], int]:
        """
        Database-level query with multi-field search, filtering, range overlaps, and sorting.
        """
        query = select(Job).options(joinedload(Job.company)).outerjoin(Company, Job.company_id == Company.id)
        count_query = select(func.count(Job.id)).outerjoin(Company, Job.company_id == Company.id)

        # 1. Keyword search (q) across title, description, requirements, responsibilities,
        # qualifications, location, company name, and skills JSON
        if q and q.strip():
            term = f"%{q.strip()}%"
            q_filter = or_(
                Job.title.ilike(term),
                Job.description.ilike(term),
                Job.requirements.ilike(term),
                Job.responsibilities.ilike(term),
                Job.qualifications.ilike(term),
                Job.location.ilike(term),
                Company.name.ilike(term),
                cast(Job.skills, String).ilike(term),
            )
            query = query.where(q_filter)
            count_query = count_query.where(q_filter)

        # 2. Location partial matching on Job.location
        if location and location.strip():
            loc_term = f"%{location.strip()}%"
            loc_filter = Job.location.ilike(loc_term)
            query = query.where(loc_filter)
            count_query = count_query.where(loc_filter)

        # 3. Specific City, State, Country filtering
        if city and city.strip():
            c_term = f"%{city.strip()}%"
            c_filter = or_(Company.city.ilike(c_term), Job.location.ilike(c_term))
            query = query.where(c_filter)
            count_query = count_query.where(c_filter)

        if state and state.strip():
            s_term = f"%{state.strip()}%"
            s_filter = or_(Company.state.ilike(s_term), Job.location.ilike(s_term))
            query = query.where(s_filter)
            count_query = count_query.where(s_filter)

        if country and country.strip():
            cntry_term = f"%{country.strip()}%"
            cntry_filter = or_(Company.country.ilike(cntry_term), Job.location.ilike(cntry_term))
            query = query.where(cntry_filter)
            count_query = count_query.where(cntry_filter)

        # 4. Employment Type filter (case-insensitive)
        if employment_type and employment_type.strip():
            et_val = employment_type.strip().upper()
            query = query.where(func.upper(Job.employment_type) == et_val)
            count_query = count_query.where(func.upper(Job.employment_type) == et_val)

        # 5. Experience Level filter (case-insensitive)
        if experience_level and experience_level.strip():
            el_val = experience_level.strip().upper()
            query = query.where(func.upper(Job.experience_level) == el_val)
            count_query = count_query.where(func.upper(Job.experience_level) == el_val)

        # 6. Company filters
        if company_id is not None:
            query = query.where(Job.company_id == company_id)
            count_query = count_query.where(Job.company_id == company_id)

        if company_name and company_name.strip():
            cn_filter = Company.name.ilike(f"%{company_name.strip()}%")
            query = query.where(cn_filter)
            count_query = count_query.where(cn_filter)

        # 7. Salary range overlap logic:
        # salary_min: Job's ceiling/offering must reach or exceed salary_min
        if salary_min is not None:
            min_condition = func.coalesce(Job.salary_max, Job.salary_min) >= salary_min
            query = query.where(min_condition)
            count_query = count_query.where(min_condition)

        # salary_max: Job's floor/offering must be within requested budget ceiling
        if salary_max is not None:
            max_condition = func.coalesce(Job.salary_min, Job.salary_max) <= salary_max
            query = query.where(max_condition)
            count_query = count_query.where(max_condition)

        # 8. Skills filter with OR semantics for multi-skill exploration
        if skills and skills.strip():
            skill_list = [s.strip() for s in skills.split(",") if s.strip()]
            if skill_list:
                skill_conditions = [
                    cast(Job.skills, String).ilike(f"%{s}%") for s in skill_list
                ]
                query = query.where(or_(*skill_conditions))
                count_query = count_query.where(or_(*skill_conditions))

        # 9. Active and published visibility constraints
        if is_active is not None:
            query = query.where(Job.is_active == is_active)
            count_query = count_query.where(Job.is_active == is_active)

        if is_published is not None:
            query = query.where(Job.is_published == is_published)
            count_query = count_query.where(Job.is_published == is_published)

        # Total count execution
        total = db.execute(count_query).scalar() or 0

        # 10. Whitelist sorting logic
        order = (sort_order or "desc").strip().lower()
        is_asc = order == "asc"
        sort_field = (sort_by or "newest").strip().lower()

        if sort_field == "relevance":
            if q and q.strip():
                q_clean = f"%{q.strip()}%"
                relevance_rank = case(
                    (Job.title.ilike(q_clean), 1),
                    (Company.name.ilike(q_clean), 2),
                    else_=3,
                )
                query = query.order_by(relevance_rank.asc(), Job.created_at.desc())
            else:
                query = query.order_by(Job.created_at.desc())
        elif sort_field == "newest":
            query = query.order_by(Job.created_at.asc(), Job.id.asc()) if is_asc else query.order_by(Job.created_at.desc(), Job.id.desc())
        elif sort_field == "oldest":
            query = query.order_by(Job.created_at.desc(), Job.id.desc()) if is_asc else query.order_by(Job.created_at.asc(), Job.id.asc())
        elif sort_field == "salary":
            salary_expr = func.coalesce(Job.salary_max, Job.salary_min)
            query = query.order_by(salary_expr.asc(), Job.id.asc()) if is_asc else query.order_by(salary_expr.desc(), Job.id.desc())
        elif sort_field == "title":
            query = query.order_by(Job.title.asc(), Job.id.asc()) if is_asc else query.order_by(Job.title.desc(), Job.id.desc())
        elif sort_field == "company":
            query = query.order_by(Company.name.asc(), Job.id.asc()) if is_asc else query.order_by(Company.name.desc(), Job.id.desc())
        else:
            query = query.order_by(Job.created_at.desc(), Job.id.desc())

        # Pagination
        offset = (page - 1) * page_size
        stmt = query.offset(offset).limit(page_size)
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def get_by_company(
        db: Session,
        company_id: int,
        page: int = 1,
        page_size: int = 50,
    ) -> Tuple[List[Job], int]:
        count_stmt = select(func.count(Job.id)).where(Job.company_id == company_id)
        total = db.execute(count_stmt).scalar() or 0

        offset = (page - 1) * page_size
        stmt = (
            select(Job)
            .options(joinedload(Job.company))
            .where(Job.company_id == company_id)
            .order_by(Job.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def create(db: Session, job_in: JobCreate, company_id: int) -> Job:
        company = db.get(Company, company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Company with id {company_id} does not exist.",
            )

        job = Job(
            company_id=company_id,
            title=job_in.title,
            description=job_in.description,
            location=job_in.location,
            employment_type=job_in.employment_type.upper(),
            experience_level=job_in.experience_level.upper(),
            salary_min=job_in.salary_min,
            salary_max=job_in.salary_max,
            salary_currency=job_in.salary_currency or "USD",
            skills=job_in.skills,
            benefits=job_in.benefits,
            requirements=job_in.requirements,
            responsibilities=job_in.responsibilities,
            qualifications=job_in.qualifications,
            application_deadline=job_in.application_deadline,
            is_active=job_in.is_active,
            is_published=job_in.is_published,
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        return job

    @staticmethod
    def update(db: Session, job: Job, job_in: JobUpdate) -> Job:
        update_data = job_in.model_dump(exclude_unset=True)

        if "employment_type" in update_data and update_data["employment_type"]:
            update_data["employment_type"] = update_data["employment_type"].upper()

        if "experience_level" in update_data and update_data["experience_level"]:
            update_data["experience_level"] = update_data["experience_level"].upper()

        for field, value in update_data.items():
            setattr(job, field, value)

        db.commit()
        db.refresh(job)
        return job

    @staticmethod
    def set_published_status(db: Session, job: Job, is_published: bool) -> Job:
        job.is_published = is_published
        db.commit()
        db.refresh(job)

        try:
            notif_type = NotificationType.JOB_PUBLISHED if is_published else NotificationType.JOB_CLOSED
            status_text = "published and live" if is_published else "unpublished/closed"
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
                        notification_type=notif_type,
                        title=f"Job Posting {status_text.capitalize()}",
                        message=f"Job '{job.title}' is now {status_text}.",
                        related_entity_type="JOB",
                        related_entity_id=job.id,
                        recipient_user=recruiter,
                    )
        except Exception:
            pass

        return job

    @staticmethod
    def set_active_status(db: Session, job: Job, is_active: bool) -> Job:
        job.is_active = is_active
        db.commit()
        db.refresh(job)
        return job

    @staticmethod
    def delete(db: Session, job: Job) -> None:
        db.delete(job)
        db.commit()


job_service = JobService()
