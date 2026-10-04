from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.company import Company
from app.models.job import Job
from app.schemas.job import JobCreate, JobUpdate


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
        location: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
        company_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Job], int]:
        query = select(Job).options(joinedload(Job.company))
        count_query = select(func.count(Job.id))

        if location:
            filter_clause = Job.location.ilike(f"%{location.strip()}%")
            query = query.where(filter_clause)
            count_query = count_query.where(filter_clause)

        if employment_type:
            filter_clause = func.upper(Job.employment_type) == employment_type.strip().upper()
            query = query.where(filter_clause)
            count_query = count_query.where(filter_clause)

        if experience_level:
            filter_clause = func.upper(Job.experience_level) == experience_level.strip().upper()
            query = query.where(filter_clause)
            count_query = count_query.where(filter_clause)

        if is_active is not None:
            query = query.where(Job.is_active == is_active)
            count_query = count_query.where(Job.is_active == is_active)

        if is_published is not None:
            query = query.where(Job.is_published == is_published)
            count_query = count_query.where(Job.is_published == is_published)

        if company_id is not None:
            query = query.where(Job.company_id == company_id)
            count_query = count_query.where(Job.company_id == company_id)

        total = db.execute(count_query).scalar() or 0

        offset = (page - 1) * page_size
        stmt = query.order_by(Job.created_at.desc()).offset(offset).limit(page_size)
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
