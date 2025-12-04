"""Project schemas."""

from datetime import date
from uuid import UUID

from app.models.project import ProjectStatus
from app.schemas.base import ORMModel


class ProjectBase(ORMModel):
    name: str
    description: str | None = None
    status: ProjectStatus = ProjectStatus.PLANNING
    due_date: date | None = None


class ProjectCreate(ProjectBase):
    team_id: UUID | None = None


class ProjectUpdate(ORMModel):
    name: str | None = None
    description: str | None = None
    status: ProjectStatus | None = None
    due_date: date | None = None
    team_id: UUID | None = None


class ProjectRead(ProjectBase):
    id: UUID
    team_id: UUID | None = None
