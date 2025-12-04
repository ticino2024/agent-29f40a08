"""Notification APIs including SSE streaming."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import notification as notification_crud
from app.db.session import get_session
from app.models.notification import Notification
from app.models.user import User
from app.schemas.notification import NotificationRead
from app.services.notifications import notification_stream

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/", response_model=list[NotificationRead])
async def list_my_notifications(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(deps.get_current_active_user),
) -> list[NotificationRead]:
    notifications = await notification_crud.list_notifications(session, current_user.id)
    return [
        NotificationRead.model_validate(notification) for notification in notifications
    ]


@router.post("/{notification_id}/read", response_model=NotificationRead)
async def mark_notification_read(
    notification_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(deps.get_current_active_user),
) -> NotificationRead:
    notification = await session.get(Notification, uuid.UUID(notification_id))
    if not notification or notification.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
        )
    updated = await notification_crud.mark_notification_read(session, notification)
    return NotificationRead.model_validate(updated)


@router.get("/stream")
async def stream_notifications_endpoint(
    current_user: User = Depends(deps.get_current_active_user),
):
    async def event_generator():
        async for event in notification_stream(current_user.id):
            yield event

    return StreamingResponse(event_generator(), media_type="text/event-stream")
