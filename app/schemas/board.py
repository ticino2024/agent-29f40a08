"""Board and column schemas."""

from uuid import UUID

from app.schemas.base import ORMModel


class ColumnBase(ORMModel):
    name: str
    position: int = 0
    wip_limit: int | None = None


class ColumnCreate(ColumnBase):
    board_id: UUID


class ColumnUpdate(ORMModel):
    name: str | None = None
    position: int | None = None
    wip_limit: int | None = None


class ColumnRead(ColumnBase):
    id: UUID
    board_id: UUID


class BoardBase(ORMModel):
    name: str
    project_id: UUID


class BoardCreate(BoardBase): ...


class BoardUpdate(ORMModel):
    name: str | None = None


class BoardRead(BoardBase):
    id: UUID
