"""Data transformation utilities.

Functions in this module accept raw data (usually parsed from CSV) and
convert it into typed Python objects ready for database insertion.  All
transformations are pure functions that can be tested independently.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, Tuple

import pandas as pd


def transform_row(row: Dict[str, str]) -> Tuple[datetime, float]:
    """Transform a raw CSV row into typed values.

    Args:
        row: A dictionary mapping column names to string values.  Expected keys
            are ``timestamp`` and ``value``.

    Returns:
        A tuple containing a timezone‑aware ``datetime`` object and a ``float``
        value.

    Raises:
        ValueError: If the timestamp or value cannot be parsed.
    """
    try:
        # Parse the timestamp; pandas returns a UTC Timestamp object when
        # ``utc=True``.  We then convert it to a Python datetime.
        ts = pd.to_datetime(row["timestamp"], utc=True)
        timestamp = ts.to_pydatetime()
    except Exception as exc:
        raise ValueError(f"Invalid timestamp '{row.get('timestamp')}'") from exc

    try:
        value = float(row["value"])
    except Exception as exc:
        raise ValueError(f"Invalid numeric value '{row.get('value')}'") from exc

    return timestamp, value