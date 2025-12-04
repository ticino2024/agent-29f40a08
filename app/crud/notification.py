"""Notification helpers."""

from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.schemas.notification import NotificationCreate


async def list_notifications(
    session: AsyncSession, user_id: UUID
) -> Sequence[Notification]:
    result = await session.execute(
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
    )
    return result.scalars().all()


async def create_notification(
    session: AsyncSession, notification_in: NotificationCreate
) -> Notification:
    notification = Notification(**notification_in.model_dump())
    session.add(notification)
    await session.commit()
    await session.refresh(notification)
    return notification


async def mark_notification_read(
    session: AsyncSession, notification: Notification
) -> Notification:
    notification.is_read = True
    await session.commit()
    await session.refresh(notification)
    return notification
