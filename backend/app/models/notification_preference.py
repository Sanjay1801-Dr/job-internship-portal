from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.user import User


class NotificationPreference(Base):
    """
    Granular user notification settings for in-app and email channels.
    Security-critical notifications bypass these settings and are always delivered.
    """
    __tablename__ = "notification_preferences"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )

    # In-App Channel Toggles
    in_app_application_updates: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    in_app_recommendations: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    in_app_recruiter_activity: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    in_app_system: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Email Channel Toggles
    email_application_updates: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_recommendations: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    email_recruiter_activity: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_system: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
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
    user: Mapped["User"] = relationship("User", back_populates="notification_preference")

    def __repr__(self) -> str:
        return f"<NotificationPreference user_id={self.user_id} email_app_updates={self.email_application_updates}>"
