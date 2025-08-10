"""Tests for the FastAPI metrics endpoint.

This test spins up the FastAPI application using a temporary SQLite
database and verifies that the `/metrics` endpoint returns the correct
daily and weekly aggregates.  It exercises the loader, models and
aggregation logic end‑to‑end without requiring a running Postgres
instance.  The environment variables are patched to point at a
temporary file so that each test run is isolated.
"""

import importlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


def test_metrics_endpoint(tmp_path, monkeypatch) -> None:
    """Verify that the `/metrics` endpoint returns aggregated sums.

    The test creates a small CSV with three records: two on the same
    day and one in the following week.  After loading the data into the
    temporary database it queries the API for both daily and weekly
    aggregations and asserts that the returned sums match the expected
    values.  The start of each period is derived using the date_trunc
    function in SQL, which returns the beginning of the day or week in
    UTC.
    """
    # Point DATABASE_URL to a temporary SQLite file
    db_path = tmp_path / "metrics.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+pysqlite:///{db_path}")
    monkeypatch.setenv("BATCH_SIZE", "10")

    # Reload modules to pick up the new environment variables
    import etl_metrics_api.db as db_module
    import etl_metrics_api.models as models_module
    import etl_metrics_api.loader as loader_module
    import etl_metrics_api.main as main_module
    importlib.reload(db_module)
    importlib.reload(models_module)
    importlib.reload(loader_module)

    # Create a sample CSV with three rows spanning two days and two weeks
    csv_content = "\n".join(
        [
            "timestamp,value",
            "2025-01-01T10:00:00Z,5",
            "2025-01-01T12:00:00Z,10",
            "2025-01-08T09:00:00Z,20",
        ]
    )
    csv_path = tmp_path / "sample.csv"
    csv_path.write_text(csv_content)
    # Load the data into the test database
    inserted = loader_module.load_csv(str(csv_path))
    assert inserted == 3

    # Reload main to ensure it binds to the reloaded db
    importlib.reload(main_module)

    client = TestClient(main_module.app)
    # Daily aggregation: should return two records (2025‑01‑01 and 2025‑01‑08)
    resp = client.get("/metrics", params={"period": "day"})
    assert resp.status_code == 200
    data = resp.json()
    # Convert to dict keyed by period
    daily = {item["period"]: item["value_sum"] for item in data}
    # Both days aggregated correctly
    assert daily["2025-01-01T00:00:00+00:00"] == 15.0
    assert daily["2025-01-08T00:00:00+00:00"] == 20.0

    # Weekly aggregation: first two rows are week 1, third row is week 2
    resp = client.get("/metrics", params={"period": "week"})
    assert resp.status_code == 200
    data = resp.json()
    weekly = {item["period"]: item["value_sum"] for item in data}
    # Week starting 2024‑12‑30 (ISO week of 1 Jan 2025) sum is 15, and
    # week starting 2025‑01‑06 sum is 20.  Date truncation returns
    # Monday of week.
    assert weekly["2024-12-30T00:00:00+00:00"] == 15.0
    assert weekly["2025-01-06T00:00:00+00:00"] == 20.0