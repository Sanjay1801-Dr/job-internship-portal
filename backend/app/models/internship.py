from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey, JSON, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.company import Company
    from app.models.application import Application


class Internship(Base):
    """
    Internship cohort listing model designed for students and early-career seekers.
    """
    __tablename__ = "internships"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    duration: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "12 Weeks", "3 Months"
    stipend: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # e.g., "$45/hr", "Paid"
    stipend_min: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True, index=True)
    stipend_max: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True)
    stipend_currency: Mapped[str] = mapped_column(
        String(10),
        default="USD",
        server_default="USD",
        nullable=False
    )
    skills: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    requirements: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    responsibilities: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    application_deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    internship_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="FULL_TIME",
        index=True
    )  # e.g., FULL_TIME, PART_TIME, REMOTE, HYBRID
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true", nullable=False, index=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true", nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationships
    company: Mapped["Company"] = relationship("Company", back_populates="internships")
    applications: Mapped[List["Application"]] = relationship(
        "Application",
        back_populates="internship",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Internship id={self.id} title='{self.title}' company_id={self.company_id}>"
