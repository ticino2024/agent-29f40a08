"""Task CRUD endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import notification as notification_crud
from app.crud import task as task_crud
from app.db.session import get_session
from app.models.notification import NotificationType
from app.models.user import User
from app.schemas.notification import NotificationCreate, NotificationRead
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.notifications import publish_notification

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=list[TaskRead])
async def list_tasks_endpoint(
    project_id: uuid.UUID | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> list[TaskRead]:
    tasks = await task_crud.list_tasks(session, project_id)
    return [TaskRead.model_validate(task) for task in tasks]


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(
    task_in: TaskCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> TaskRead:
    task = await task_crud.create_task(session, task_in)
    if task_in.assignee_id:
        notification = await notification_crud.create_notification(
            session,
            NotificationCreate(
                user_id=task_in.assignee_id,
                message=f"Task '{task.title}' assigned to you",
                type=NotificationType.TASK,
            ),
        )
        payload = NotificationRead.model_validate(notification).model_dump()
        await publish_notification(task_in.assignee_id, payload)
    return TaskRead.model_validate(task)


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task_endpoint(
    task_id: str,
    task_in: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> TaskRead:
    task = await task_crud.get_task(session, uuid.UUID(task_id))
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    updated = await task_crud.update_task(session, task, task_in)
    return TaskRead.model_validate(updated)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
    task_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> None:
    task = await task_crud.get_task(session, uuid.UUID(task_id))
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    await task_crud.delete_task(session, task)
