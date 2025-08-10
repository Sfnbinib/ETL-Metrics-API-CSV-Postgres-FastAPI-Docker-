"""CSV loading utility.

This module provides a function for reading metric data from CSV files in
batches, transforming each row into typed values and writing it to the
database.  Duplicate rows (based on a content hash) are automatically
skipped thanks to a uniqueness constraint on the `row_hash` column.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd
from sqlalchemy.exc import IntegrityError

from .db import ENGINE, get_session
from .models import Base, MetricRecord
from .transform import transform_row


def _iter_csv(file_path: Path, batch_size: int) -> Iterable[pd.DataFrame]:
    """Yield chunks of a CSV file as pandas DataFrames.

    Reading in chunks avoids loading very large files into memory.  The
    function uses the built‑in pandas chunking support.

    Args:
        file_path: Path to the CSV file.
        batch_size: Number of rows per chunk.

    Yields:
        DataFrame: a DataFrame containing up to ``batch_size`` rows.
    """
    return pd.read_csv(
        file_path,
        chunksize=batch_size,
        dtype=str,  # keep raw strings for transform_row
    )


def load_csv(file_path: str, batch_size: Optional[int] = None) -> int:
    """Load data from a CSV file into the database.

    The file is read in batches to reduce memory usage.  Each row is
    transformed into typed values and inserted into the database with a
    unique row hash to prevent duplicates.

    Args:
        file_path: Path to the input CSV file.
        batch_size: Number of rows to process at a time.  If ``None``,
            defaults to the value of the ``BATCH_SIZE`` environment variable
            or 1000.

    Returns:
        int: The number of new records inserted.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If rows cannot be transformed due to invalid formats.
    """
    csv_path = Path(file_path)
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    import os  # local import to avoid circular dependency
    batch_size = batch_size or int(os.getenv("BATCH_SIZE", "1000"))

    # Ensure tables exist
    Base.metadata.create_all(bind=ENGINE)

    inserted_count = 0
    for chunk in _iter_csv(csv_path, batch_size=batch_size):
        records = []
        for _, row in chunk.iterrows():
            # Transform each row into typed values
            ts, value = transform_row(row)
            # Compute a stable MD5 hash over the original string representation
            raw_str = f"{row['timestamp']},{row['value']}"
            row_hash = hashlib.md5(raw_str.encode("utf-8")).hexdigest()
            records.append(MetricRecord(timestamp=ts, value=value, row_hash=row_hash))

        with get_session() as session:
            for rec in records:
                session.add(rec)
                try:
                    session.flush()
                    inserted_count += 1
                except IntegrityError:
                    # Duplicate entry; ignore and rollback this addition
                    session.rollback()
    return inserted_count