"""Persistence helpers for conversation sessions."""

import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import (
    ConversationMessage,
    ConversationSession,
    MessageRole,
)


async def get_or_create_session(
    session: AsyncSession, session_id: uuid.UUID | None, owner_id: uuid.UUID
) -> ConversationSession:
    if session_id:
        existing = await session.get(ConversationSession, session_id)
        if existing:
            return existing
    conversation = ConversationSession(owner_id=owner_id)
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)
    return conversation


async def list_messages(
    session: AsyncSession, conversation_id: uuid.UUID
) -> Sequence[ConversationMessage]:
    result = await session.execute(
        select(ConversationMessage)
        .where(ConversationMessage.session_id == conversation_id)
        .order_by(ConversationMessage.created_at)
    )
    return result.scalars().all()


async def add_message(
    session: AsyncSession, conversation_id: uuid.UUID, role: MessageRole, content: str
) -> ConversationMessage:
    message = ConversationMessage(
        session_id=conversation_id, role=role, content=content
    )
    session.add(message)
    await session.commit()
    await session.refresh(message)
    return message
