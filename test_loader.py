"""Tests for the CSV loader."""

from pathlib import Path

import pytest

from etl_metrics_api.loader import load_csv


def test_load_csv_idempotent(tmp_path, monkeypatch):
    """Loading the same file twice should insert the row only once."""
    # Create a temporary CSV file
    csv_content = "timestamp,value\n2025-01-01T00:00:00Z,10\n"
    csv_path = tmp_path / "data.csv"
    csv_path.write_text(csv_content)

    # Use an SQLite database for testing
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+pysqlite:///{db_path}")
    monkeypatch.setenv("BATCH_SIZE", "10")

    # First load should insert one row
    inserted1 = load_csv(str(csv_path))
    assert inserted1 == 1

    # Second load should skip duplicate and insert zero new rows
    inserted2 = load_csv(str(csv_path))
    assert inserted2 == 0