"""User domain model."""

import uuid
from enum import Enum

from sqlalchemy import Boolean, Enum as SAEnum, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class UserRole(str, Enum):
    """Supported authorization roles."""

    ADMIN = "admin"
    MANAGER = "manager"
    MEMBER = "member"


class User(Base, TimestampMixin):
    """Represents an authenticated end-user."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(
        String(320), nullable=False, unique=True, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(1024), nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole), default=UserRole.MEMBER, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    teams = relationship("Team", secondary="team_members", back_populates="members")
    tasks = relationship("Task", back_populates="assignee")
    notifications = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )
    conversations = relationship(
        "ConversationSession", back_populates="owner", cascade="all, delete-orphan"
    )
