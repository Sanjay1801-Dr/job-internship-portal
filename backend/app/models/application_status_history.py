from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.user import User


class ApplicationStatusHistory(Base):
    """
    Append-only audit trail tracking every application status transition.
    """
    __tablename__ = "application_status_history"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    old_status: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )
    new_status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    changed_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )
    comment: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )

    # Relationships
    application: Mapped["Application"] = relationship(
        "Application",
        back_populates="status_history",
    )
    user: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[changed_by_id],
    )

    @property
    def changed_by(self) -> Optional[int]:
        return self.changed_by_id

    @changed_by.setter
    def changed_by(self, value: Optional[int]):
        self.changed_by_id = value

    def __init__(self, **kwargs):
        if "changed_by" in kwargs and "changed_by_id" not in kwargs:
            val = kwargs.pop("changed_by")
            if isinstance(val, int):
                kwargs["changed_by_id"] = val
            elif hasattr(val, "id"):
                kwargs["changed_by_id"] = val.id
        if "old_status" in kwargs and hasattr(kwargs["old_status"], "value"):
            kwargs["old_status"] = kwargs["old_status"].value
        if "new_status" in kwargs and hasattr(kwargs["new_status"], "value"):
            kwargs["new_status"] = kwargs["new_status"].value
        super().__init__(**kwargs)

    def __repr__(self) -> str:
        return (
            f"<ApplicationStatusHistory id={self.id} app_id={self.application_id} "
            f"{self.old_status}->{self.new_status} at={self.changed_at}>"
        )
