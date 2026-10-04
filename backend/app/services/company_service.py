from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.user import User, UserRole
from app.models.job import Job
from app.models.internship import Internship
from app.schemas.company import (
    CompanyCreate,
    CompanyUpdate,
    CompanyCompletionResponse,
    CompanySummaryResponse,
)


class CompanyService:
    @staticmethod
    def calculate_completion(company: Company) -> CompanyCompletionResponse:
        """
        Deterministic calculation of company profile completion percentage (0% - 100%).
        Breakdown:
        - Company Name: 15%
        - Description: 15%
        - Industry: 10%
        - Company Size: 10%
        - Website: 10%
        - Location: 10%
        - Logo: 10%
        - Founded Year: 5%
        - LinkedIn / Social Links: 5%
        - Contact Information: 10%
        Total: 100%
        """
        sections = [
            ("Company Name", 15, bool(company.name and company.name.strip())),
            ("Description", 15, bool(company.description and company.description.strip())),
            ("Industry", 10, bool(company.industry and company.industry.strip())),
            ("Company Size", 10, bool(company.company_size and company.company_size.strip())),
            ("Website", 10, bool(company.website and company.website.strip())),
            (
                "Location",
                10,
                bool(
                    (company.location and company.location.strip())
                    or (company.city and company.city.strip())
                ),
            ),
            ("Logo", 10, bool(company.logo_url and company.logo_url.strip())),
            ("Founded Year", 5, bool(company.founded_year is not None)),
            (
                "LinkedIn / Social Links",
                5,
                bool(
                    (company.linkedin_url and company.linkedin_url.strip())
                    or (company.github_url and company.github_url.strip())
                    or (company.twitter_url and company.twitter_url.strip())
                ),
            ),
            (
                "Contact Information",
                10,
                bool(
                    (company.email and company.email.strip())
                    or (company.phone and company.phone.strip())
                ),
            ),
        ]

        total_score = 0
        completed = []
        missing = []

        for name, weight, is_present in sections:
            if is_present:
                total_score += weight
                completed.append(name)
            else:
                missing.append(name)

        return CompanyCompletionResponse(
            percentage=total_score,
            completed_sections=completed,
            missing_sections=missing,
        )

    @staticmethod
    def get_by_id(db: Session, company_id: int) -> Optional[Company]:
        return db.get(Company, company_id)

    @staticmethod
    def get_by_name(db: Session, name: str) -> Optional[Company]:
        stmt = select(Company).where(func.lower(Company.name) == name.strip().lower())
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_multi(
        db: Session,
        page: int = 1,
        page_size: int = 10,
        name: Optional[str] = None,
        industry: Optional[str] = None,
        location: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        company_size: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Tuple[List[Company], int]:
        filters = []
        if name:
            filters.append(Company.name.ilike(f"%{name.strip()}%"))
        if industry:
            filters.append(Company.industry.ilike(f"%{industry.strip()}%"))
        if location:
            filters.append(Company.location.ilike(f"%{location.strip()}%"))
        if city:
            filters.append(Company.city.ilike(f"%{city.strip()}%"))
        if state:
            filters.append(Company.state.ilike(f"%{state.strip()}%"))
        if country:
            filters.append(Company.country.ilike(f"%{country.strip()}%"))
        if company_size:
            filters.append(Company.company_size == company_size.strip())
        if is_active is not None:
            filters.append(Company.is_active == is_active)

        count_stmt = select(func.count(Company.id))
        if filters:
            count_stmt = count_stmt.where(*filters)
        total = db.execute(count_stmt).scalar() or 0

        offset = (page - 1) * page_size
        stmt = select(Company)
        if filters:
            stmt = stmt.where(*filters)
        stmt = stmt.order_by(Company.created_at.desc()).offset(offset).limit(page_size)

        items = list(db.execute(stmt).scalars().all())
        return items, total

    @classmethod
    def create(
        cls,
        db: Session,
        company_in: CompanyCreate,
        creator_user: Optional[User] = None,
    ) -> Company:
        # Check name uniqueness
        existing_company = cls.get_by_name(db, company_in.name)
        if existing_company:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A company with name '{company_in.name}' already exists.",
            )

        # If created by recruiter, check if recruiter already has a company
        if creator_user and creator_user.role == UserRole.RECRUITER and creator_user.company_id:
            existing_recruiter_company = cls.get_by_id(db, creator_user.company_id)
            if existing_recruiter_company:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Recruiter is already associated with an existing company.",
                )

        company = Company(
            name=company_in.name,
            legal_name=company_in.legal_name,
            description=company_in.description,
            website=company_in.website,
            industry=company_in.industry,
            company_size=company_in.company_size,
            founded_year=company_in.founded_year,
            email=company_in.email,
            phone=company_in.phone,
            location=company_in.location,
            city=company_in.city,
            state=company_in.state,
            country=company_in.country,
            logo_url=company_in.logo_url,
            linkedin_url=company_in.linkedin_url,
            github_url=company_in.github_url,
            twitter_url=company_in.twitter_url,
            is_active=True,
        )
        db.add(company)
        db.commit()
        db.refresh(company)

        # Associate recruiter with newly created company
        if creator_user and creator_user.role == UserRole.RECRUITER:
            creator_user.company_id = company.id
            db.commit()
            db.refresh(creator_user)

        return company

    @classmethod
    def update(cls, db: Session, company: Company, company_in: CompanyUpdate) -> Company:
        update_data = company_in.model_dump(exclude_unset=True)

        if "name" in update_data and update_data["name"] != company.name:
            existing_company = cls.get_by_name(db, update_data["name"])
            if existing_company and existing_company.id != company.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"A company with name '{update_data['name']}' already exists.",
                )

        for field, value in update_data.items():
            setattr(company, field, value)

        db.commit()
        db.refresh(company)
        return company

    @staticmethod
    def delete(db: Session, company: Company) -> None:
        db.delete(company)
        db.commit()

    @classmethod
    def get_summary(cls, db: Session, company: Company) -> CompanySummaryResponse:
        completion = cls.calculate_completion(company)

        # Get count of associated jobs
        job_count = db.execute(
            select(func.count(Job.id)).where(Job.company_id == company.id)
        ).scalar() or 0

        # Get count of associated internships
        internship_count = db.execute(
            select(func.count(Internship.id)).where(Internship.company_id == company.id)
        ).scalar() or 0

        # Get count of associated recruiters
        recruiter_count = db.execute(
            select(func.count(User.id)).where(User.company_id == company.id)
        ).scalar() or 0

        return CompanySummaryResponse(
            id=company.id,
            name=company.name,
            is_active=company.is_active,
            profile_completion=completion,
            total_jobs=job_count,
            total_internships=internship_count,
            total_recruiters=recruiter_count,
        )


company_service = CompanyService()
