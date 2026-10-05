import enum
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, Enum as SQLAlchemyEnum, UniqueConstraint, CheckConstraint, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.job import Job
    from app.models.internship import Internship
    from app.models.resume import Resume
    from app.models.application_status_history import ApplicationStatusHistory


class ApplicationStatus(str, enum.Enum):
    SUBMITTED = "SUBMITTED"
    APPLIED = "APPLIED"          # Backwards compatibility for Phase 2 test fixtures
    UNDER_REVIEW = "UNDER_REVIEW"
    SHORTLISTED = "SHORTLISTED"
    INTERVIEW = "INTERVIEW"
    ACCEPTED = "ACCEPTED"
    SELECTED = "SELECTED"        # Backwards compatibility for Phase 2 test fixtures
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"

    @classmethod
    def _missing_(cls, value: object):
        if isinstance(value, str):
            val_upper = value.upper().strip()
            for member in cls:
                if member.value == val_upper or member.name == val_upper:
                    return member
        return None


# Valid state transitions for applications
VALID_STATUS_TRANSITIONS = {
    ApplicationStatus.SUBMITTED: {
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.WITHDRAWN,
    },
    ApplicationStatus.APPLIED: {
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.WITHDRAWN,
    },
    ApplicationStatus.UNDER_REVIEW: {
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.INTERVIEW,
        ApplicationStatus.REJECTED,
        ApplicationStatus.WITHDRAWN,
    },
    ApplicationStatus.SHORTLISTED: {
        ApplicationStatus.INTERVIEW,
        ApplicationStatus.ACCEPTED,
        ApplicationStatus.SELECTED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.WITHDRAWN,
    },
    ApplicationStatus.INTERVIEW: {
        ApplicationStatus.ACCEPTED,
        ApplicationStatus.SELECTED,
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.WITHDRAWN,
    },
    ApplicationStatus.ACCEPTED: set(),
    ApplicationStatus.SELECTED: set(),
    ApplicationStatus.REJECTED: {
        ApplicationStatus.UNDER_REVIEW,  # Re-opening workflow
    },
    ApplicationStatus.WITHDRAWN: set(),
}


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
        default=ApplicationStatus.SUBMITTED,
        index=True
    )

    cover_letter: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    applicant_name_snapshot: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )
    applicant_email_snapshot: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )
    withdrawn_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    applied_at: Mapped[datetime] = mapped_column(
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

    created_at = synonym("applied_at")

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="applications")
    job: Mapped[Optional["Job"]] = relationship("Job", back_populates="applications")
    internship: Mapped[Optional["Internship"]] = relationship("Internship", back_populates="applications")
    resume: Mapped[Optional["Resume"]] = relationship("Resume", back_populates="applications")
    status_history: Mapped[List["ApplicationStatusHistory"]] = relationship(
        "ApplicationStatusHistory",
        back_populates="application",
        order_by="ApplicationStatusHistory.changed_at.asc(), ApplicationStatusHistory.id.asc()",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        target = f"job_id={self.job_id}" if self.job_id else f"internship_id={self.internship_id}"
        return f"<Application id={self.id} user_id={self.user_id} {target} status='{self.status.value}'>"
