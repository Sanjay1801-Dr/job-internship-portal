from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.notification import (
    NotificationListResponse,
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate,
    NotificationResponse,
    UnreadCountResponse,
)
from app.services.notification_service import NotificationService

router = APIRouter(tags=["Notifications"])


@router.get(
    "/notifications",
    response_model=NotificationListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Notifications",
    description="Returns a paginated list of notifications for the authenticated user, ordered newest first.",
)
def get_notifications(
    unread_only: bool = Query(False, description="Filter for unread notifications only"),
    type: Optional[str] = Query(None, description="Optional notification type filter"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> NotificationListResponse:
    items, total = NotificationService.get_notifications(
        db=db,
        user_id=current_user.id,
        unread_only=unread_only,
        notification_type=type,
        page=page,
        page_size=page_size,
    )
    unread_count = NotificationService.get_unread_count(db=db, user_id=current_user.id)
    return NotificationListResponse(
        items=[NotificationResponse.model_validate(n) for n in items],
        total=total,
        page=page,
        page_size=page_size,
        unread_count=unread_count,
    )


@router.get(
    "/notifications/unread-count",
    response_model=UnreadCountResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Unread Notification Count",
    description="Returns the total count of unread notifications for the authenticated user.",
)
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> UnreadCountResponse:
    count = NotificationService.get_unread_count(db=db, user_id=current_user.id)
    return UnreadCountResponse(unread_count=count)


@router.get(
    "/notifications/{notification_id}",
    response_model=NotificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Notification Details",
    description="Returns details for a specific notification. Users may only access their own notifications.",
)
def get_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> NotificationResponse:
    notification = NotificationService.get_notification_by_id(
        db=db,
        user_id=current_user.id,
        notification_id=notification_id,
    )
    return NotificationResponse.model_validate(notification)


@router.patch(
    "/notifications/{notification_id}/read",
    response_model=NotificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Mark Notification as Read",
    description="Marks a specific notification as read.",
)
def mark_notification_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> NotificationResponse:
    notification = NotificationService.mark_as_read(
        db=db,
        user_id=current_user.id,
        notification_id=notification_id,
    )
    return NotificationResponse.model_validate(notification)


@router.post(
    "/notifications/mark-all-read",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    summary="Mark All Notifications as Read",
    description="Marks all unread notifications for the authenticated user as read.",
)
def mark_all_as_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Dict[str, Any]:
    count = NotificationService.mark_all_as_read(
        db=db,
        user_id=current_user.id,
    )
    return {
        "success": True,
        "marked_read_count": count,
        "message": f"Successfully marked {count} notification(s) as read.",
    }


@router.get(
    "/notification-preferences",
    response_model=NotificationPreferenceResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Notification Preferences",
    description="Returns the notification channel preferences for the authenticated user.",
)
def get_preferences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> NotificationPreferenceResponse:
    pref = NotificationService.get_or_create_preferences(
        db=db,
        user_id=current_user.id,
    )
    return NotificationPreferenceResponse.model_validate(pref)


@router.put(
    "/notification-preferences",
    response_model=NotificationPreferenceResponse,
    status_code=status.HTTP_200_OK,
    summary="Update Notification Preferences",
    description="Updates the notification channel preferences for the authenticated user.",
)
def update_preferences(
    payload: NotificationPreferenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> NotificationPreferenceResponse:
    pref = NotificationService.update_preferences(
        db=db,
        user_id=current_user.id,
        payload=payload,
    )
    return NotificationPreferenceResponse.model_validate(pref)
