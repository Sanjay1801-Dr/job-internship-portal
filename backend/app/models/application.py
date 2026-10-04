import enum
from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, Enum as SQLAlchemyEnum, UniqueConstraint, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.job import Job
    from app.models.internship import Internship
    from app.models.resume import Resume


class ApplicationStatus(str, enum.Enum):
    APPLIED = "APPLIED"
    UNDER_REVIEW = "UNDER_REVIEW"
    SHORTLISTED = "SHORTLISTED"
    INTERVIEW = "INTERVIEW"
    SELECTED = "SELECTED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"


class Application(Base):
    """
    Application model representing candidate submissions for jobs or internship programs.
    """
    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint(
            "(job_id IS NOT NULL AND internship_id IS NULL) OR (job_id IS NULL AND internship_id IS NOT NULL)",
            name="ck_application_target_exclusive"
        ),
        UniqueConstraint("user_id", "job_id", name="uq_user_job_application"),
        UniqueConstraint("user_id", "internship_id", name="uq_user_internship_application"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    job_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    internship_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("internships.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    resume_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("resumes.id", ondelete="SET NULL"),
        nullable=True
    )
    status: Mapped[ApplicationStatus] = mapped_column(
        SQLAlchemyEnum(ApplicationStatus, native_enum=False),
        nullable=False,
        default=ApplicationStatus.APPLIED,
        index=True
    )

    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="applications")
    job: Mapped[Optional["Job"]] = relationship("Job", back_populates="applications")
    internship: Mapped[Optional["Internship"]] = relationship("Internship", back_populates="applications")
    resume: Mapped[Optional["Resume"]] = relationship("Resume", back_populates="applications")

    def __repr__(self) -> str:
        target = f"job_id={self.job_id}" if self.job_id else f"internship_id={self.internship_id}"
        return f"<Application id={self.id} user_id={self.user_id} {target} status='{self.status.value}'>"
