from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    notification_type: str
    title: str
    message: str
    related_entity_type: Optional[str] = None
    related_entity_id: Optional[int] = None
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime


class NotificationListResponse(BaseModel):
    items: List[NotificationResponse]
    total: int
    page: int
    page_size: int
    unread_count: int


class UnreadCountResponse(BaseModel):
    unread_count: int


class NotificationPreferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    in_app_application_updates: bool = True
    in_app_recommendations: bool = True
    in_app_recruiter_activity: bool = True
    in_app_system: bool = True

    email_application_updates: bool = True
    email_recommendations: bool = False
    email_recruiter_activity: bool = True
    email_system: bool = True
    updated_at: Optional[datetime] = None


class NotificationPreferenceUpdate(BaseModel):
    in_app_application_updates: Optional[bool] = None
    in_app_recommendations: Optional[bool] = None
    in_app_recruiter_activity: Optional[bool] = None
    in_app_system: Optional[bool] = None

    email_application_updates: Optional[bool] = None
    email_recommendations: Optional[bool] = None
    email_recruiter_activity: Optional[bool] = None
    email_system: Optional[bool] = None
