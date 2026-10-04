from typing import List, Optional, Tuple
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate


class CompanyService:
    @staticmethod
    def get_by_id(db: Session, company_id: int) -> Optional[Company]:
        return db.get(Company, company_id)

    @staticmethod
    def get_multi(db: Session, page: int = 1, page_size: int = 10) -> Tuple[List[Company], int]:
        count_stmt = select(func.count(Company.id))
        total = db.execute(count_stmt).scalar() or 0

        offset = (page - 1) * page_size
        stmt = (
            select(Company)
            .order_by(Company.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list(db.execute(stmt).scalars().all())
        return items, total

    @staticmethod
    def create(db: Session, company_in: CompanyCreate) -> Company:
        company = Company(
            name=company_in.name,
            description=company_in.description,
            website=company_in.website,
            industry=company_in.industry,
            company_size=company_in.company_size,
            location=company_in.location,
            logo_url=company_in.logo_url,
        )
        db.add(company)
        db.commit()
        db.refresh(company)
        return company

    @staticmethod
    def update(db: Session, company: Company, company_in: CompanyUpdate) -> Company:
        update_data = company_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(company, field, value)

        db.commit()
        db.refresh(company)
        return company

    @staticmethod
    def delete(db: Session, company: Company) -> None:
        db.delete(company)
        db.commit()


company_service = CompanyService()
