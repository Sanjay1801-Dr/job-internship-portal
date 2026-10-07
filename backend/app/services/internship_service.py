import re
from typing import List, Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import String, case, cast, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.company import Company
from app.models.internship import Internship
from app.models.notification import NotificationType
from app.models.user import User
from app.schemas.internship import InternshipCreate, InternshipUpdate
from app.services.notification_service import NotificationService


def extract_numeric_stipend(val: Optional[str]) -> Optional[float]:
    """Helper to extract a numeric stipend value from strings like '$40/hr' or '$10,000'."""
    if not val:
        return None
    cleaned = (
        val.replace("$", "")
        .replace(",", "")
        .replace("/hr", "")
        .replace("/hour", "")
        .replace("/mo", "")
        .replace("/month", "")
        .replace("/wk", "")
        .replace("/week", "")
        .strip()
    )
    try:
        return float(cleaned)
    except ValueError:
        nums = re.findall(r"\d+(?:\.\d+)?", cleaned)
        if nums:
            return float(nums[0])
        return None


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
        q: Optional[str] = None,
        location: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        internship_type: Optional[str] = None,
        company_id: Optional[int] = None,
        company_name: Optional[str] = None,
        stipend_min: Optional[float] = None,
        stipend_max: Optional[float] = None,
        skills: Optional[str] = None,
        sort_by: Optional[str] = "newest",
        sort_order: Optional[str] = "desc",
        is_active: Optional[bool] = None,
        is_published: Optional[bool] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> Tuple[List[Internship], int]:
        """
        Database-level query with multi-field search, filtering, range overlaps, and sorting.
        """
        query = select(Internship).options(joinedload(Internship.company)).outerjoin(Company, Internship.company_id == Company.id)
        count_query = select(func.count(Internship.id)).outerjoin(Company, Internship.company_id == Company.id)

        # 1. Keyword search (q)
        if q and q.strip():
            term = f"%{q.strip()}%"
            q_filter = or_(
                Internship.title.ilike(term),
                Internship.description.ilike(term),
                Internship.requirements.ilike(term),
                Internship.responsibilities.ilike(term),
                Internship.location.ilike(term),
                Company.name.ilike(term),
                cast(Internship.skills, String).ilike(term),
            )
            query = query.where(q_filter)
            count_query = count_query.where(q_filter)

        # 2. Location partial matching on Internship.location
        if location and location.strip():
            loc_term = f"%{location.strip()}%"
            loc_filter = Internship.location.ilike(loc_term)
            query = query.where(loc_filter)
            count_query = count_query.where(loc_filter)

        # 3. Specific City, State, Country filtering
        if city and city.strip():
            c_term = f"%{city.strip()}%"
            c_filter = or_(Company.city.ilike(c_term), Internship.location.ilike(c_term))
            query = query.where(c_filter)
            count_query = count_query.where(c_filter)

        if state and state.strip():
            s_term = f"%{state.strip()}%"
            s_filter = or_(Company.state.ilike(s_term), Internship.location.ilike(s_term))
            query = query.where(s_filter)
            count_query = count_query.where(s_filter)

        if country and country.strip():
            cntry_term = f"%{country.strip()}%"
            cntry_filter = or_(Company.country.ilike(cntry_term), Internship.location.ilike(cntry_term))
            query = query.where(cntry_filter)
            count_query = count_query.where(cntry_filter)

        # 4. Internship Type filter (case-insensitive)
        if internship_type and internship_type.strip():
            it_val = internship_type.strip().upper()
            query = query.where(func.upper(Internship.internship_type) == it_val)
            count_query = count_query.where(func.upper(Internship.internship_type) == it_val)

        # 5. Company filters
        if company_id is not None:
            query = query.where(Internship.company_id == company_id)
            count_query = count_query.where(Internship.company_id == company_id)

        if company_name and company_name.strip():
            cn_filter = Company.name.ilike(f"%{company_name.strip()}%")
            query = query.where(cn_filter)
            count_query = count_query.where(cn_filter)

        # 6. Stipend range overlap logic
        if stipend_min is not None:
            min_cond = func.coalesce(Internship.stipend_max, Internship.stipend_min) >= stipend_min
            query = query.where(min_cond)
            count_query = count_query.where(min_cond)

        if stipend_max is not None:
            max_cond = func.coalesce(Internship.stipend_min, Internship.stipend_max) <= stipend_max
            query = query.where(max_cond)
            count_query = count_query.where(max_cond)

        # 7. Skills filter with OR semantics
        if skills and skills.strip():
            skill_list = [s.strip() for s in skills.split(",") if s.strip()]
            if skill_list:
                skill_conditions = [
                    cast(Internship.skills, String).ilike(f"%{s}%") for s in skill_list
                ]
                query = query.where(or_(*skill_conditions))
                count_query = count_query.where(or_(*skill_conditions))

        # 8. Active and published flags
        if is_active is not None:
            query = query.where(Internship.is_active == is_active)
            count_query = count_query.where(Internship.is_active == is_active)

        if is_published is not None:
            query = query.where(Internship.is_published == is_published)
            count_query = count_query.where(Internship.is_published == is_published)

        total = db.execute(count_query).scalar() or 0

        # 9. Whitelist sorting logic
        order = (sort_order or "desc").strip().lower()
        is_asc = order == "asc"
        sort_field = (sort_by or "newest").strip().lower()

        if sort_field == "relevance":
            if q and q.strip():
                q_clean = f"%{q.strip()}%"
                relevance_rank = case(
                    (Internship.title.ilike(q_clean), 1),
                    (Company.name.ilike(q_clean), 2),
                    else_=3,
                )
                query = query.order_by(relevance_rank.asc(), Internship.created_at.desc())
            else:
                query = query.order_by(Internship.created_at.desc())
        elif sort_field == "newest":
            query = query.order_by(Internship.created_at.asc(), Internship.id.asc()) if is_asc else query.order_by(Internship.created_at.desc(), Internship.id.desc())
        elif sort_field == "oldest":
            query = query.order_by(Internship.created_at.desc(), Internship.id.desc()) if is_asc else query.order_by(Internship.created_at.asc(), Internship.id.asc())
        elif sort_field == "stipend":
            stipend_expr = func.coalesce(Internship.stipend_max, Internship.stipend_min)
            query = query.order_by(stipend_expr.asc(), Internship.id.asc()) if is_asc else query.order_by(stipend_expr.desc(), Internship.id.desc())
        elif sort_field == "title":
            query = query.order_by(Internship.title.asc(), Internship.id.asc()) if is_asc else query.order_by(Internship.title.desc(), Internship.id.desc())
        elif sort_field == "company":
            query = query.order_by(Company.name.asc(), Internship.id.asc()) if is_asc else query.order_by(Company.name.desc(), Internship.id.desc())
        else:
            query = query.order_by(Internship.created_at.desc(), Internship.id.desc())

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

        # Parse numeric stipend if not explicitly supplied
        s_min = internship_in.stipend_min
        s_max = internship_in.stipend_max
        if s_min is None and internship_in.stipend:
            extracted = extract_numeric_stipend(internship_in.stipend)
            if extracted is not None and extracted >= 0:
                s_min = extracted
                if s_max is None:
                    s_max = extracted

        internship = Internship(
            company_id=company_id,
            title=internship_in.title,
            description=internship_in.description,
            location=internship_in.location,
            duration=internship_in.duration,
            stipend=internship_in.stipend,
            stipend_min=s_min,
            stipend_max=s_max,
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

        # If stipend is updated and stipend_min is not explicitly passed, re-extract
        if "stipend" in update_data and "stipend_min" not in update_data:
            extracted = extract_numeric_stipend(update_data["stipend"])
            if extracted is not None and extracted >= 0:
                update_data["stipend_min"] = extracted
                if "stipend_max" not in update_data:
                    update_data["stipend_max"] = extracted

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

        try:
            notif_type = NotificationType.INTERNSHIP_PUBLISHED if is_published else NotificationType.INTERNSHIP_CLOSED
            status_text = "published and live" if is_published else "unpublished/closed"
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
                        notification_type=notif_type,
                        title=f"Internship Posting {status_text.capitalize()}",
                        message=f"Internship '{internship.title}' is now {status_text}.",
                        related_entity_type="INTERNSHIP",
                        related_entity_id=internship.id,
                        recipient_user=recruiter,
                    )
        except Exception:
            pass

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
