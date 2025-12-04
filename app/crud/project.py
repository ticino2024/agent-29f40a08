"""Project CRUD operations."""

from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


async def list_projects(session: AsyncSession) -> Sequence[Project]:
    result = await session.execute(select(Project).order_by(Project.created_at.desc()))
    return result.scalars().all()


async def get_project(session: AsyncSession, project_id: UUID) -> Project | None:
    return await session.get(Project, project_id)


async def create_project(session: AsyncSession, project_in: ProjectCreate) -> Project:
    project = Project(**project_in.model_dump())
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project


async def update_project(
    session: AsyncSession, db_project: Project, project_in: ProjectUpdate
) -> Project:
    data = project_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(db_project, field, value)
    await session.commit()
    await session.refresh(db_project)
    return db_project


async def delete_project(session: AsyncSession, db_project: Project) -> None:
    await session.delete(db_project)
    await session.commit()
