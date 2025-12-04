"""Board and column endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import board as board_crud
from app.db.session import get_session
from app.models.board import Board, Column
from app.models.user import User
from app.schemas.board import (
    BoardCreate,
    BoardRead,
    BoardUpdate,
    ColumnCreate,
    ColumnRead,
    ColumnUpdate,
)

router = APIRouter(prefix="/boards", tags=["boards"])


@router.get("/project/{project_id}", response_model=list[BoardRead])
async def list_project_boards(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> list[BoardRead]:
    boards = await board_crud.list_boards(session, uuid.UUID(project_id))
    return [BoardRead.model_validate(board) for board in boards]


@router.post("/", response_model=BoardRead, status_code=status.HTTP_201_CREATED)
async def create_board_endpoint(
    board_in: BoardCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> BoardRead:
    board = await board_crud.create_board(session, board_in)
    return BoardRead.model_validate(board)


@router.patch("/{board_id}", response_model=BoardRead)
async def update_board_endpoint(
    board_id: str,
    board_in: BoardUpdate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> BoardRead:
    board = await session.get(Board, uuid.UUID(board_id))
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Board not found"
        )
    updated = await board_crud.update_board(session, board, board_in)
    return BoardRead.model_validate(updated)


@router.delete("/{board_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_board_endpoint(
    board_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> None:
    board = await session.get(Board, uuid.UUID(board_id))
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Board not found"
        )
    await board_crud.delete_board(session, board)


@router.post("/columns", response_model=ColumnRead, status_code=status.HTTP_201_CREATED)
async def create_column_endpoint(
    column_in: ColumnCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> ColumnRead:
    column = await board_crud.create_column(session, column_in)
    return ColumnRead.model_validate(column)


@router.patch("/columns/{column_id}", response_model=ColumnRead)
async def update_column_endpoint(
    column_id: str,
    column_in: ColumnUpdate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> ColumnRead:
    column = await session.get(Column, uuid.UUID(column_id))
    if not column:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Column not found"
        )
    updated = await board_crud.update_column(session, column, column_in)
    return ColumnRead.model_validate(updated)


@router.delete("/columns/{column_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_column_endpoint(
    column_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_active_user),
) -> None:
    column = await session.get(Column, uuid.UUID(column_id))
    if not column:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Column not found"
        )
    await board_crud.delete_column(session, column)
