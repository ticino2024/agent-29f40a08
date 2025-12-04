"""Notification streaming service built on asyncio queues."""

import asyncio
import json
from collections import defaultdict
from typing import AsyncGenerator
from uuid import UUID

from app.core.config import get_settings

settings = get_settings()

_channels: dict[UUID, asyncio.Queue[str]] = defaultdict(
    lambda: asyncio.Queue(maxsize=settings.notification_channel_capacity)
)


async def publish_notification(user_id: UUID, payload: dict) -> None:
    """Fan-out notification payloads to subscriber queues."""
    queue = _channels[user_id]
    message = json.dumps(payload, default=str)
    try:
        queue.put_nowait(message)
    except asyncio.QueueFull:
        # Drop oldest entry to make room
        _ = queue.get_nowait()
        queue.put_nowait(message)


async def notification_stream(user_id: UUID) -> AsyncGenerator[str, None]:
    """Yield notification events for Server Sent Event streaming."""
    queue = _channels[user_id]
    try:
        while True:
            message = await queue.get()
            yield f"data: {message}\n\n"
    finally:
        if queue.empty():
            _channels.pop(user_id, None)
