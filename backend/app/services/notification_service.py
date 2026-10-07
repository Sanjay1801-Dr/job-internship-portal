import logging
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.models.notification import Notification, NotificationType
from app.models.notification_preference import NotificationPreference
from app.models.user import User
from app.schemas.notification import NotificationPreferenceUpdate
from app.services.email_service import email_service

logger = logging.getLogger(__name__)


class NotificationService:
    @staticmethod
    def get_or_create_preferences(db: Session, user_id: int) -> NotificationPreference:
        """Fetch or create default notification settings for user."""
        pref = (
            db.query(NotificationPreference)
            .filter(NotificationPreference.user_id == user_id)
            .first()
        )
        if not pref:
            pref = NotificationPreference(
                user_id=user_id,
                in_app_application_updates=True,
                in_app_recommendations=True,
                in_app_recruiter_activity=True,
                in_app_system=True,
                email_application_updates=True,
                email_recommendations=False,
                email_recruiter_activity=True,
                email_system=True,
            )
            db.add(pref)
            db.commit()
            db.refresh(pref)
        return pref

    @classmethod
    def update_preferences(
        cls,
        db: Session,
        user_id: int,
        payload: NotificationPreferenceUpdate
    ) -> NotificationPreference:
        """Update user notification channel preferences."""
        pref = cls.get_or_create_preferences(db, user_id)
        
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None and hasattr(pref, field):
                setattr(pref, field, value)
        
        pref.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(pref)
        return pref

    @classmethod
    def should_deliver(
        cls,
        pref: NotificationPreference,
        notification_type: str,
        channel: str  # "in_app" or "email"
    ) -> bool:
        """
        Evaluate if a notification type should be delivered through specified channel.
        Security-critical notifications can NEVER be suppressed.
        """
        if notification_type == NotificationType.SECURITY:
            return True

        if channel == "in_app":
            if notification_type in [
                NotificationType.APPLICATION_SUBMITTED,
                NotificationType.APPLICATION_STATUS_CHANGED,
                NotificationType.APPLICATION_WITHDRAWN,
                NotificationType.INTERVIEW_SCHEDULED,
            ]:
                return pref.in_app_application_updates
            elif notification_type == NotificationType.NEW_APPLICATION_RECEIVED:
                return pref.in_app_recruiter_activity
            elif notification_type in [
                NotificationType.JOB_PUBLISHED,
                NotificationType.JOB_CLOSED,
                NotificationType.INTERNSHIP_PUBLISHED,
                NotificationType.INTERNSHIP_CLOSED,
            ]:
                return pref.in_app_recruiter_activity or pref.in_app_recommendations
            elif notification_type == NotificationType.SYSTEM:
                return pref.in_app_system
            return True

        elif channel == "email":
            if notification_type in [
                NotificationType.APPLICATION_SUBMITTED,
                NotificationType.APPLICATION_STATUS_CHANGED,
                NotificationType.APPLICATION_WITHDRAWN,
                NotificationType.INTERVIEW_SCHEDULED,
            ]:
                return pref.email_application_updates
            elif notification_type == NotificationType.NEW_APPLICATION_RECEIVED:
                return pref.email_recruiter_activity
            elif notification_type in [
                NotificationType.JOB_PUBLISHED,
                NotificationType.JOB_CLOSED,
                NotificationType.INTERNSHIP_PUBLISHED,
                NotificationType.INTERNSHIP_CLOSED,
            ]:
                return pref.email_recruiter_activity or pref.email_recommendations
            elif notification_type == NotificationType.SYSTEM:
                return pref.email_system
            return False

        return False

    @classmethod
    def create_notification(
        cls,
        db: Session,
        user_id: int,
        notification_type: str,
        title: str,
        message: str,
        related_entity_type: Optional[str] = None,
        related_entity_id: Optional[int] = None,
        background_tasks: Optional[BackgroundTasks] = None,
        recipient_user: Optional[User] = None,
        email_template_name: Optional[str] = None,
        email_context: Optional[dict] = None,
        force_security: bool = False,
    ) -> Optional[Notification]:
        """
        Central notification factory: evaluates preferences, saves in-app notification,
        and schedules email delivery via BackgroundTasks if permitted.
        """
        pref = cls.get_or_create_preferences(db, user_id)
        
        # In-App Delivery Check
        deliver_in_app = force_security or cls.should_deliver(pref, notification_type, "in_app")
        notification = None

        if deliver_in_app:
            notification = Notification(
                user_id=user_id,
                notification_type=notification_type,
                title=title,
                message=message,
                related_entity_type=related_entity_type,
                related_entity_id=related_entity_id,
                is_read=False,
            )
            db.add(notification)
            db.commit()
            db.refresh(notification)

        # Email Delivery Check
        deliver_email = force_security or cls.should_deliver(pref, notification_type, "email")
        if deliver_email:
            # Resolve user recipient email
            target_user = recipient_user or db.query(User).filter(User.id == user_id).first()
            if target_user and target_user.email:
                ctx = email_context or {}
                ctx.setdefault("user_name", target_user.full_name)
                ctx.setdefault("message", message)
                ctx.setdefault("subject", title)

                rendered = email_service.render_template(
                    template_name=email_template_name or "generic",
                    context=ctx
                )

                if background_tasks:
                    background_tasks.add_task(
                        email_service.send_email,
                        recipient_email=target_user.email,
                        subject=rendered["subject"],
                        text_body=rendered["text_body"],
                        html_body=rendered["html_body"],
                        event_type=notification_type,
                    )
                else:
                    # Synchronous fallback dispatch
                    email_service.send_email(
                        recipient_email=target_user.email,
                        subject=rendered["subject"],
                        text_body=rendered["text_body"],
                        html_body=rendered["html_body"],
                        event_type=notification_type,
                    )

        return notification

    @classmethod
    def get_notifications(
        cls,
        db: Session,
        user_id: int,
        unread_only: bool = False,
        notification_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Notification], int]:
        """Query user's notifications with pagination, filters, and newest-first ordering."""
        query = db.query(Notification).filter(Notification.user_id == user_id)

        if unread_only:
            query = query.filter(Notification.is_read == False)  # noqa: E712

        if notification_type:
            query = query.filter(Notification.notification_type == notification_type.upper().strip())

        total = query.count()
        items = (
            query.order_by(desc(Notification.created_at), desc(Notification.id))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    @classmethod
    def get_unread_count(cls, db: Session, user_id: int) -> int:
        """Count unread notifications for a user."""
        return (
            db.query(func.count(Notification.id))
            .filter(Notification.user_id == user_id, Notification.is_read == False)  # noqa: E712
            .scalar()
            or 0
        )

    @classmethod
    def get_notification_by_id(
        cls,
        db: Session,
        user_id: int,
        notification_id: int
    ) -> Notification:
        """Retrieve a specific notification enforcing user ownership."""
        notification = (
            db.query(Notification)
            .filter(Notification.id == notification_id)
            .first()
        )
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found."
            )
        if notification.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this notification."
            )
        return notification

    @classmethod
    def mark_as_read(
        cls,
        db: Session,
        user_id: int,
        notification_id: int
    ) -> Notification:
        """Mark single notification as read."""
        notification = cls.get_notification_by_id(db, user_id, notification_id)
        if not notification.is_read:
            notification.is_read = True
            notification.read_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(notification)
        return notification

    @classmethod
    def mark_all_as_read(cls, db: Session, user_id: int) -> int:
        """Mark all unread notifications for a user as read."""
        unread_notifications = (
            db.query(Notification)
            .filter(Notification.user_id == user_id, Notification.is_read == False)  # noqa: E712
            .all()
        )
        count = len(unread_notifications)
        now = datetime.now(timezone.utc)
        for notif in unread_notifications:
            notif.is_read = True
            notif.read_at = now
        db.commit()
        return count
