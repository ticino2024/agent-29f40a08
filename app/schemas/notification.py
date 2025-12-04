"""Notification schemas for streaming updates."""

from datetime import datetime
from uuid import UUID

from app.models.notification import NotificationType
from app.schemas.base import ORMModel


class NotificationCreate(ORMModel):
    user_id: UUID
    message: str
    type: NotificationType = NotificationType.SYSTEM


class NotificationRead(NotificationCreate):
    id: UUID
    is_read: bool = False
    created_at: datetime
