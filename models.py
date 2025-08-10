"""SQLAlchemy model definitions.

The ETL process writes cleaned records into the `metric_records` table.  Each
row contains a timestamp, a floating‑point value and a content hash that
serves as a natural key.  A uniqueness constraint on the hash column
prevents duplicate inserts when the same CSV file is loaded multiple times.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class MetricRecord(Base):
    """Represents a single row of metric data.

    Attributes:
        id: surrogate primary key.
        timestamp: point in time associated with the measurement.
        value: numeric measurement value.
        row_hash: MD5 hash of the raw row, used for deduplication.
    """

    __tablename__ = "metric_records"
    __table_args__ = (UniqueConstraint("row_hash", name="uq_metric_records_row_hash"),)

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    timestamp: datetime = Column(DateTime(timezone=True), nullable=False)
    value: float = Column(Float, nullable=False)
    row_hash: str = Column(String(32), nullable=False)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<MetricRecord id={self.id} timestamp={self.timestamp!r} value={self.value}>"