"""Tests for the transform module."""

from datetime import datetime

import pytest

from etl_metrics_api.transform import transform_row


def test_transform_row_valid():
    raw = {"timestamp": "2025-01-01T12:00:00Z", "value": "42"}
    ts, value = transform_row(raw)
    assert isinstance(ts, datetime)
    # Ensure timezone info is present (UTC)
    assert ts.tzinfo is not None
    assert value == 42.0


@pytest.mark.parametrize(
    "raw",
    [
        {"timestamp": "invalid", "value": "1"},
        {"timestamp": "2025-01-01T00:00:00Z", "value": "not a number"},
    ],
)
def test_transform_row_invalid(raw):
    with pytest.raises(ValueError):
        transform_row(raw)