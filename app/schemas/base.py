"""Shared schema helpers."""

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Base class enabling SQLAlchemy ORM translation."""

    model_config = ConfigDict(from_attributes=True)
