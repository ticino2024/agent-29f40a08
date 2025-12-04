"""Project analytics aggregation helpers."""

from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.task import Task, TaskStatus

settings = get_settings()


async def compute_project_analytics(
    session: AsyncSession, project_id: UUID
) -> dict[str, Any]:
    """Aggregate status counts, throughput, and SLA indicators."""
    status_counts = await _status_counts(session, project_id)
    throughput = await _throughput(session, project_id)
    overdue = await _overdue_count(session, project_id)

    return {
        "status_breakdown": status_counts,
        "weekly_throughput": throughput,
        "overdue_tasks": overdue,
    }


async def _status_counts(session: AsyncSession, project_id: UUID) -> dict[str, int]:
    result = await session.execute(
        select(Task.status, func.count(Task.id))
        .where(Task.project_id == project_id)
        .group_by(Task.status)
    )
    counts = Counter({status.value: count for status, count in result.all()})
    for status in TaskStatus:
        counts.setdefault(status.value, 0)
    return dict(counts)


async def _throughput(session: AsyncSession, project_id: UUID) -> int:
    window_start = datetime.now(timezone.utc) - timedelta(
        days=settings.analytics_window_days
    )
    result = await session.execute(
        select(func.count(Task.id)).where(
            Task.project_id == project_id,
            Task.updated_at >= window_start,
            Task.status == TaskStatus.DONE,
        )
    )
    return result.scalar_one() or 0


async def _overdue_count(session: AsyncSession, project_id: UUID) -> int:
    now = datetime.now(timezone.utc).date()
    result = await session.execute(
        select(func.count(Task.id)).where(
            Task.project_id == project_id,
            Task.due_date.is_not(None),
            Task.due_date < now,
            Task.status != TaskStatus.DONE,
        )
    )
    return result.scalar_one() or 0
