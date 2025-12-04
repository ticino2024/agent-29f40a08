"""Project CRUD API."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import project as project_crud
from app.db.session import get_session
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("/", response_model=list[ProjectRead])
async def list_projects(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> list[ProjectRead]:
    projects = await project_crud.list_projects(session)
    return [ProjectRead.model_validate(project) for project in projects]


@router.post("/", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_in: ProjectCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> ProjectRead:
    project = await project_crud.create_project(session, project_in)
    return ProjectRead.model_validate(project)


@router.get("/{project_id}", response_model=ProjectRead)
async def read_project(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> ProjectRead:
    project = await project_crud.get_project(session, uuid.UUID(project_id))
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
    return ProjectRead.model_validate(project)


@router.patch("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: str,
    project_in: ProjectUpdate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> ProjectRead:
    project = await project_crud.get_project(session, uuid.UUID(project_id))
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
    updated = await project_crud.update_project(session, project, project_in)
    return ProjectRead.model_validate(updated)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> None:
    project = await project_crud.get_project(session, uuid.UUID(project_id))
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
    await project_crud.delete_project(session, project)
