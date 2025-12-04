"""User management routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import user as user_crud
from app.db.session import get_session
from app.models.user import User
from app.schemas.user import UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
async def read_current_user(
    current_user: User = Depends(deps.get_current_active_user),
) -> UserRead:
    return UserRead.model_validate(current_user)


@router.get("/", response_model=list[UserRead])
async def list_all_users(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_admin),
) -> list[UserRead]:
    users = await user_crud.list_users(session)
    return [UserRead.model_validate(user) for user in users]


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(
    user_id: str,
    user_update: UserUpdate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(deps.get_current_admin),
) -> UserRead:
    db_user = await user_crud.get_user(session, uuid.UUID(user_id))
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    updated = await user_crud.update_user(session, db_user, user_update)
    return UserRead.model_validate(updated)
