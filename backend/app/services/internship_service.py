from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.internship import Internship
from app.schemas.internship import InternshipCreate, InternshipUpdate


class InternshipService:
    @staticmethod
    def get_by_id(db: Session, internship_id: int) -> Optional[Internship]:
        return db.get(Internship, internship_id)

    @staticmethod
    def get_multi(
        db: Session,
        location: Optional[str] = None,
        internship_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        company_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Internship], int]:
        query = select(Internship)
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

        if company_id is not None:
            query = query.where(Internship.company_id == company_id)
            count_query = count_query.where(Internship.company_id == company_id)

        total = db.execute(count_query).scalar() or 0

        offset = (page - 1) * page_size
        stmt = query.order_by(Internship.created_at.desc()).offset(offset).limit(page_size)
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def create(db: Session, internship_in: InternshipCreate) -> Internship:
        company = db.get(Company, internship_in.company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Company with id {internship_in.company_id} does not exist.",
            )

        internship = Internship(
            company_id=internship_in.company_id,
            title=internship_in.title,
            description=internship_in.description,
            location=internship_in.location,
            duration=internship_in.duration,
            stipend=internship_in.stipend,
            skills=internship_in.skills,
            internship_type=internship_in.internship_type.upper(),
            is_active=internship_in.is_active,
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
    def delete(db: Session, internship: Internship) -> None:
        db.delete(internship)
        db.commit()


internship_service = InternshipService()
