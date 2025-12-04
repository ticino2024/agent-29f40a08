"""LangChain agent endpoints."""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.db.session import get_session
from app.models.user import User
from app.schemas.agent import AgentQuery, AgentResponse
from app.services import agent as agent_service

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/invoke", response_model=AgentResponse)
async def invoke_agent(
    query: AgentQuery,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(deps.get_current_active_user),
) -> AgentResponse:
    result = await agent_service.invoke_agent(session, current_user, query)
    return AgentResponse(**result)


@router.post("/stream")
async def stream_agent(
    query: AgentQuery,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(deps.get_current_active_user),
):
    async def event_generator():
        async for chunk in agent_service.stream_agent_response(
            session, current_user, query
        ):
            yield f"data: {chunk}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
