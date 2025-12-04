"""Task schemas."""

from datetime import date
from uuid import UUID

from app.models.task import TaskPriority, TaskStatus
from app.schemas.base import ORMModel


class TaskBase(ORMModel):
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.BACKLOG
    priority: TaskPriority = TaskPriority.MEDIUM
    estimate_points: int | None = None
    due_date: date | None = None
    position: int = 0


class TaskCreate(TaskBase):
    project_id: UUID
    column_id: UUID
    assignee_id: UUID | None = None


class TaskUpdate(ORMModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    estimate_points: int | None = None
    due_date: date | None = None
    column_id: UUID | None = None
    assignee_id: UUID | None = None
    position: int | None = None


class TaskRead(TaskBase):
    id: UUID
    project_id: UUID
    column_id: UUID
    assignee_id: UUID | None = None
