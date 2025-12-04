"""Tool definitions for the Kanban LangChain agent."""

from typing import Callable

from langchain.tools import StructuredTool
from pydantic import BaseModel, Field


class ProjectInsightInput(BaseModel):
    project_name: str = Field(..., description="Name of the project to analyze")


class TaskFilterInput(BaseModel):
    query: str = Field(
        ..., description="Free-form filter such as status:in_progress assignee:alex"
    )


class NotificationInput(BaseModel):
    limit: int = Field(5, ge=1, le=20)


class KnowledgeSearchInput(BaseModel):
    question: str = Field(
        ..., description="Question to search against the knowledge base"
    )


def build_toolkit(
    project_lookup: Callable[[str], str],
    task_search: Callable[[str], str],
    analytics_lookup: Callable[[str], str],
    notification_fetch: Callable[[int], str],
    knowledge_search: Callable[[str], str],
) -> list[StructuredTool]:
    """Create structured tools that wrap domain functions."""
    tools: list[StructuredTool] = [
        StructuredTool.from_function(
            name="project_overview",
            description="Summarize a project with status, due date, and key risks.",
            func=project_lookup,
            args_schema=ProjectInsightInput,
        ),
        StructuredTool.from_function(
            name="task_search",
            description="Filter tasks using free-form criteria such as status:, assignee:, priority:, column:.",
            func=task_search,
            args_schema=TaskFilterInput,
        ),
        StructuredTool.from_function(
            name="project_analytics",
            description="Retrieve KPI metrics (status breakdown, throughput, overdue count) for a project name.",
            func=analytics_lookup,
            args_schema=ProjectInsightInput,
        ),
        StructuredTool.from_function(
            name="latest_notifications",
            description="Return the latest notifications for the current user.",
            func=notification_fetch,
            args_schema=NotificationInput,
        ),
        StructuredTool.from_function(
            name="knowledge_search",
            description="Perform RAG search across the knowledge base for onboarding docs and best practices.",
            func=knowledge_search,
            args_schema=KnowledgeSearchInput,
        ),
    ]
    return tools
