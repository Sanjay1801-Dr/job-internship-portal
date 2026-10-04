from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.company import Company
from app.models.internship import Internship
from app.schemas.internship import InternshipCreate, InternshipUpdate


class InternshipService:
    @staticmethod
    def get_by_id(db: Session, internship_id: int) -> Optional[Internship]:
        stmt = (
            select(Internship)
            .options(joinedload(Internship.company))
            .where(Internship.id == internship_id)
        )
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_multi(
        db: Session,
        location: Optional[str] = None,
        internship_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
        company_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Internship], int]:
        query = select(Internship).options(joinedload(Internship.company))
        count_query = select(func.count(Internship.id))

        if location:
            filter_clause = Internship.location.ilike(f"%{location.strip()}%")
            query = query.where(filter_clause)
            count_query = count_query.where(filter_clause)

        if internship_type:
            filter_clause = func.upper(Internship.internship_type) == internship_type.strip().upper()
            query = query.where(filter_clause)
            count_query = count_query.where(filter_clause)

        if is_active is not None:
            query = query.where(Internship.is_active == is_active)
            count_query = count_query.where(Internship.is_active == is_active)

        if is_published is not None:
            query = query.where(Internship.is_published == is_published)
            count_query = count_query.where(Internship.is_published == is_published)

        if company_id is not None:
            query = query.where(Internship.company_id == company_id)
            count_query = count_query.where(Internship.company_id == company_id)

        total = db.execute(count_query).scalar() or 0

        offset = (page - 1) * page_size
        stmt = query.order_by(Internship.created_at.desc()).offset(offset).limit(page_size)
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def get_by_company(
        db: Session,
        company_id: int,
        page: int = 1,
        page_size: int = 50,
    ) -> Tuple[List[Internship], int]:
        count_stmt = select(func.count(Internship.id)).where(Internship.company_id == company_id)
        total = db.execute(count_stmt).scalar() or 0

        offset = (page - 1) * page_size
        stmt = (
            select(Internship)
            .options(joinedload(Internship.company))
            .where(Internship.company_id == company_id)
            .order_by(Internship.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def create(db: Session, internship_in: InternshipCreate, company_id: int) -> Internship:
        company = db.get(Company, company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Company with id {company_id} does not exist.",
            )

        internship = Internship(
            company_id=company_id,
            title=internship_in.title,
            description=internship_in.description,
            location=internship_in.location,
            duration=internship_in.duration,
            stipend=internship_in.stipend,
            stipend_currency=internship_in.stipend_currency or "USD",
            skills=internship_in.skills,
            requirements=internship_in.requirements,
            responsibilities=internship_in.responsibilities,
            start_date=internship_in.start_date,
            application_deadline=internship_in.application_deadline,
            internship_type=internship_in.internship_type.upper(),
            is_active=internship_in.is_active,
            is_published=internship_in.is_published,
        )
        db.add(internship)
        db.commit()
        db.refresh(internship)
        return internship

    @staticmethod
    def update(db: Session, internship: Internship, internship_in: InternshipUpdate) -> Internship:
        update_data = internship_in.model_dump(exclude_unset=True)

        if "internship_type" in update_data and update_data["internship_type"]:
            update_data["internship_type"] = update_data["internship_type"].upper()

        for field, value in update_data.items():
            setattr(internship, field, value)

        db.commit()
        db.refresh(internship)
        return internship

    @staticmethod
    def set_published_status(db: Session, internship: Internship, is_published: bool) -> Internship:
        internship.is_published = is_published
        db.commit()
        db.refresh(internship)
        return internship

    @staticmethod
    def set_active_status(db: Session, internship: Internship, is_active: bool) -> Internship:
        internship.is_active = is_active
        db.commit()
        db.refresh(internship)
        return internship

    @staticmethod
    def delete(db: Session, internship: Internship) -> None:
        db.delete(internship)
        db.commit()


internship_service = InternshipService()
