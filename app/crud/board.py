"""CRUD helpers for boards and columns."""

from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.board import Board, Column
from app.schemas.board import BoardCreate, BoardUpdate, ColumnCreate, ColumnUpdate


async def list_boards(session: AsyncSession, project_id: UUID) -> Sequence[Board]:
    result = await session.execute(select(Board).where(Board.project_id == project_id))
    return result.scalars().all()


async def create_board(session: AsyncSession, board_in: BoardCreate) -> Board:
    board = Board(**board_in.model_dump())
    session.add(board)
    await session.commit()
    await session.refresh(board)
    return board


async def update_board(
    session: AsyncSession, db_board: Board, board_in: BoardUpdate
) -> Board:
    data = board_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(db_board, field, value)
    await session.commit()
    await session.refresh(db_board)
    return db_board


async def delete_board(session: AsyncSession, db_board: Board) -> None:
    await session.delete(db_board)
    await session.commit()


async def create_column(session: AsyncSession, column_in: ColumnCreate) -> Column:
    column = Column(**column_in.model_dump())
    session.add(column)
    await session.commit()
    await session.refresh(column)
    return column


async def update_column(
    session: AsyncSession, db_column: Column, column_in: ColumnUpdate
) -> Column:
    data = column_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(db_column, field, value)
    await session.commit()
    await session.refresh(db_column)
    return db_column


async def delete_column(session: AsyncSession, db_column: Column) -> None:
    await session.delete(db_column)
    await session.commit()
