"""Schemas used by the LangChain agent endpoints."""

from uuid import UUID

from pydantic import Field

from app.schemas.base import ORMModel


class AgentQuery(ORMModel):
    conversation_id: UUID | None = None
    prompt: str = Field(min_length=2)


class AgentStreamChunk(ORMModel):
    conversation_id: UUID
    content: str
    is_final: bool = False


class AgentResponse(ORMModel):
    conversation_id: UUID
    content: str
    metrics: dict[str, float] | None = None
