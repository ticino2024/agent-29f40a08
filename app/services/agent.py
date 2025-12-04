"""LangChain agent orchestration and streaming utilities."""

from __future__ import annotations

import asyncio
import json
import uuid
from typing import Any, AsyncGenerator, Callable

from fastapi import HTTPException, status
from langchain.agents import create_tool_calling_agent
from langchain.agents.agent import AgentExecutor
from langchain.callbacks.streaming_aiter import AsyncIteratorCallbackHandler
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.agent.prompt import SYSTEM_PROMPT
from app.agent.tools import build_toolkit
from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.crud import conversation as conversation_crud
from app.crud.notification import list_notifications
from app.models.project import Project
from app.models.task import Task
from app.models.user import User
from app.models.conversation import MessageRole
from app.schemas.agent import AgentQuery
from app.schemas.notification import NotificationRead
from app.schemas.project import ProjectRead
from app.schemas.task import TaskRead
from app.services import analytics as analytics_service
from app.services.memory import to_langchain_messages
from app.services.rag import search_knowledge_base

settings = get_settings()
logger = get_logger(__name__)


def _build_llm(callbacks: list | None = None):
    """Instantiate an LLM client based on configured provider."""
    provider = settings.llm_provider
    if provider == "anthropic":
        return ChatAnthropic(
            model=settings.anthropic_model,
            api_key=settings.anthropic_api_key,
            streaming=settings.streaming_enabled,
            callbacks=callbacks or [],
        )
    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.openai_api_key,
        streaming=settings.streaming_enabled,
        callbacks=callbacks or [],
    )


def _prompt_template() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="history"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
            ("human", "{input}"),
        ]
    )


async def _load_domain_context(
    session: AsyncSession, user: User
) -> tuple[list[dict], list[dict], dict[str, Any], list[NotificationRead]]:
    project_result = await session.execute(select(Project))
    task_result = await session.execute(select(Task))
    projects = project_result.scalars().all()
    tasks = task_result.scalars().all()

    project_models = [
        ProjectRead.model_validate(project).model_dump() for project in projects
    ]
    task_models = [TaskRead.model_validate(task).model_dump() for task in tasks]

    analytics: dict[str, Any] = {}
    for project in project_models:
        analytics[
            project["name"].lower()
        ] = await analytics_service.compute_project_analytics(session, project["id"])

    notifications = await list_notifications(session, user.id)
    notification_models = [
        NotificationRead(
            id=notification.id,
            user_id=notification.user_id,
            message=notification.message,
            type=notification.type,
            is_read=notification.is_read,
            created_at=notification.created_at,
        )
        for notification in notifications[:20]
    ]

    return project_models, task_models, analytics, notification_models


def _build_lookup_functions(
    projects: list[dict],
    tasks: list[dict],
    analytics: dict[str, Any],
    notifications: list[NotificationRead],
) -> tuple[
    Callable[[str], str],
    Callable[[str], str],
    Callable[[str], str],
    Callable[[int], str],
    Callable[[str], str],
]:
    def project_lookup(project_name: str) -> str:
        match = next(
            (p for p in projects if p["name"].lower() == project_name.lower()), None
        )
        if not match:
            return f"No project named {project_name}."
        return json.dumps(match, default=str)

    def task_search(query: str) -> str:
        tokens = {
            token.split(":", 1)[0].lower(): token.split(":", 1)[1]
            for token in query.split()
            if ":" in token
        }
        filtered = tasks
        for key, value in tokens.items():
            value_lower = value.lower()
            if key == "status":
                filtered = [
                    task
                    for task in filtered
                    if task.get("status", "").lower() == value_lower
                ]
            elif key == "assignee":
                filtered = [
                    task
                    for task in filtered
                    if str(task.get("assignee_id") or "").lower() == value_lower
                ]
            elif key == "priority":
                filtered = [
                    task
                    for task in filtered
                    if task.get("priority", "").lower() == value_lower
                ]
            elif key == "project":
                filtered = [
                    task for task in filtered if str(task.get("project_id")) == value
                ]
            elif key == "column":
                filtered = [
                    task for task in filtered if str(task.get("column_id")) == value
                ]
        return (
            json.dumps(filtered[:20], default=str)
            if filtered
            else "No tasks matched the criteria."
        )

    def analytics_lookup(project_name: str) -> str:
        key = project_name.lower()
        if key not in analytics:
            return f"No analytics available for {project_name}."
        return json.dumps(analytics[key], default=str)

    def notification_fetch(limit: int = 5) -> str:
        limited = notifications[:limit]
        return (
            json.dumps([notif.model_dump() for notif in limited], default=str)
            if limited
            else "No notifications."
        )

    def knowledge_lookup(question: str) -> str:
        results = search_knowledge_base(question)
        if not results:
            return "No knowledge base passages found."
        return json.dumps(results, default=str)

    return (
        project_lookup,
        task_search,
        analytics_lookup,
        notification_fetch,
        knowledge_lookup,
    )


async def _prepare_agent_state(
    session: AsyncSession, user: User, query: AgentQuery
) -> tuple[uuid.UUID, list, list]:
    conversation = await conversation_crud.get_or_create_session(
        session, query.conversation_id, user.id
    )
    history_records = await conversation_crud.list_messages(session, conversation.id)
    history_messages = to_langchain_messages(list(history_records))

    projects, tasks, analytics, notifications = await _load_domain_context(
        session, user
    )
    (
        project_lookup,
        task_search,
        analytics_lookup,
        notification_fetch,
        knowledge_lookup,
    ) = _build_lookup_functions(projects, tasks, analytics, notifications)
    tools = build_toolkit(
        project_lookup,
        task_search,
        analytics_lookup,
        notification_fetch,
        knowledge_lookup,
    )
    return conversation.id, history_messages, tools


async def stream_agent_response(
    session: AsyncSession,
    user: User,
    query: AgentQuery,
) -> AsyncGenerator[str, None]:
    """Stream agent tokens as Server Sent Events payload strings."""
    conversation_id, history_messages, tools = await _prepare_agent_state(
        session, user, query
    )

    await conversation_crud.add_message(
        session, conversation_id, MessageRole.USER, query.prompt
    )

    callback = AsyncIteratorCallbackHandler()
    llm = _build_llm(callbacks=[callback])
    prompt = _prompt_template()
    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, handle_parsing_errors=True)

    run_task = asyncio.create_task(
        executor.ainvoke(
            {
                "input": query.prompt,
                "history": history_messages,
                "agent_scratchpad": [],
            }
        )
    )

    try:
        async for token in callback.aiter():
            chunk = json.dumps(
                {
                    "conversation_id": str(conversation_id),
                    "content": token,
                    "is_final": False,
                },
                default=str,
            )
            yield chunk
    except Exception as exc:
        run_task.cancel()
        logger.error("Agent stream failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Agent stream interrupted",
        ) from exc

    result = await run_task
    response_text = result.get("output", "")
    await conversation_crud.add_message(
        session, conversation_id, MessageRole.ASSISTANT, response_text
    )

    final_chunk = json.dumps(
        {
            "conversation_id": str(conversation_id),
            "content": response_text,
            "is_final": True,
        },
        default=str,
    )
    yield final_chunk


async def invoke_agent(
    session: AsyncSession, user: User, query: AgentQuery
) -> dict[str, Any]:
    """Non-streaming helper leveraged by integration tests."""
    conversation_id, history_messages, tools = await _prepare_agent_state(
        session, user, query
    )
    await conversation_crud.add_message(
        session, conversation_id, MessageRole.USER, query.prompt
    )

    llm = _build_llm()
    prompt = _prompt_template()
    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, handle_parsing_errors=True)

    result = await executor.ainvoke(
        {"input": query.prompt, "history": history_messages, "agent_scratchpad": []}
    )
    response_text = result.get("output", "")
    await conversation_crud.add_message(
        session, conversation_id, MessageRole.ASSISTANT, response_text
    )

    return {
        "conversation_id": str(conversation_id),
        "content": response_text,
        "is_final": True,
    }
