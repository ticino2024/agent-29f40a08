"""Task CRUD helpers."""

from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


async def list_tasks(
    session: AsyncSession, project_id: UUID | None = None
) -> Sequence[Task]:
    query = select(Task).order_by(Task.position)
    if project_id:
        query = query.where(Task.project_id == project_id)
    result = await session.execute(query)
    return result.scalars().all()


async def get_task(session: AsyncSession, task_id: UUID) -> Task | None:
    return await session.get(Task, task_id)


async def create_task(session: AsyncSession, task_in: TaskCreate) -> Task:
    task = Task(**task_in.model_dump())
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def update_task(
    session: AsyncSession, db_task: Task, task_in: TaskUpdate
) -> Task:
    data = task_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(db_task, field, value)
    await session.commit()
    await session.refresh(db_task)
    return db_task


async def delete_task(session: AsyncSession, db_task: Task) -> None:
    await session.delete(db_task)
    await session.commit()
