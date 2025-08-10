"""FastAPI application exposing aggregated metrics.

The `/metrics` endpoint returns sums of the stored metric values grouped by
day or by week.  It accepts a ``period`` query parameter that controls
the grouping granularity.  Results are ordered by the grouping column.
"""

from __future__ import annotations

from enum import Enum
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .db import get_session
from .models import MetricRecord


class Period(str, Enum):
    """Supported aggregation periods for the metrics endpoint."""

    day = "day"
    week = "week"


class MetricAggregate(BaseModel):
    period: str
    value_sum: float


app = FastAPI(title="Metrics API", version="0.1.0")


def get_db() -> Session:
    """FastAPI dependency that yields a database session."""
    with get_session() as session:
        yield session


@app.get("/metrics", response_model=List[MetricAggregate])
def read_metrics(
    period: Period = Query(Period.day, description="Group metrics by day or week"),
    db: Session = Depends(get_db),
) -> List[MetricAggregate]:
    """Return aggregated sums of metric values.

    Groups metric records by day or by week and computes the sum of
    ``value`` for each group.

    Args:
        period: Aggregation period, one of ``day`` or ``week``.
        db: Injected SQLAlchemy session.

    Returns:
        A list of objects with ``period`` (ISO formatted date string) and
        ``value_sum`` (float) fields.
    """
    # Determine the appropriate date truncation function
    if period == Period.day:
        group_expr = func.date_trunc("day", MetricRecord.timestamp)
    elif period == Period.week:
        group_expr = func.date_trunc("week", MetricRecord.timestamp)
    else:
        raise HTTPException(status_code=400, detail="Invalid period")

    stmt = (
        select(group_expr.label("period"), func.sum(MetricRecord.value).label("value_sum"))
        .group_by(group_expr)
        .order_by(group_expr)
    )
    results = db.execute(stmt).all()
    # Convert to Pydantic models
    return [
        MetricAggregate(period=row.period.isoformat(), value_sum=row.value_sum)
        for row in results
    ]