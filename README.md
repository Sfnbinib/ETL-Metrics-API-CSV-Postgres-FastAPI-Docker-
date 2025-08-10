# ETL → Metrics API

This repository contains a minimal **extract‑transform‑load (ETL)** pipeline and
an accompanying **REST API** for exploring aggregated metrics.  The goal of
this project is to demonstrate the basics of data engineering: reading raw
CSV data, applying simple transformations, loading it into a relational
database with idempotency guarantees, and exposing a small FastAPI service
to query aggregated statistics over that data.

## Features

- **CSV ingestion** – read one or more CSV files in configurable batches and
  validate/clean each row.  Rows are uniquely identified by a content hash
  so that reloading the same file will not create duplicates.
- **PostgreSQL storage** – persist the cleaned records into a Postgres table
  using SQLAlchemy.  A composite index on the content hash ensures
  idempotency.
- **Transformation layer** – convert raw strings into typed Python values
  (e.g. timestamps and numeric values) before insertion.  This layer is
  separated into its own module for ease of testing.
- **Metrics API** – a lightweight FastAPI application exposes a single
  endpoint, `/metrics`, which returns aggregated sums of the metric values
  grouped by day or by week.  Additional aggregation strategies can be
  implemented easily.
- **Docker‑based deployment** – a `docker-compose.yml` file defines a
  repeatable development environment with a Postgres database and the API
  service.  A small `Dockerfile` is included for building the API image.
- **Testing and CI** – simple pytest tests exercise the loader, the
  transformation logic and the API endpoint.  A GitHub Actions workflow
  installs dependencies, runs a linter and executes the tests on every
  push.

## Project structure

```
etl_metrics_api/
├── README.md             – English overview (this file)
├── README_RU.md          – Russian overview
├── requirements.txt      – Python dependencies
├── .env.sample           – example environment configuration
├── docker-compose.yml    – compose file for development
├── Dockerfile            – image for the API service
├── etl_metrics_api/
│   ├── __init__.py       – package initialisation
│   ├── db.py             – database engine/session setup
│   ├── models.py         – SQLAlchemy models
│   ├── transform.py      – data transformation functions
│   ├── loader.py         – batch CSV loader with idempotency
│   ├── main.py           – FastAPI application exposing `/metrics`
│   └── tests/
│       ├── conftest.py
│       ├── test_loader.py
│       ├── test_transform.py
│       └── test_api.py
└── .github/
    └── workflows/
        └── ci.yml       – GitHub Actions workflow for lint & tests
```

## Prerequisites

This project targets Python 3.11+.  To run the API locally you will need
Docker and Docker Compose installed for the database service.  At runtime
the application expects the following environment variables (see
`.env.sample`):

- `DATABASE_URL` – a SQLAlchemy‑compatible connection string pointing at
  your Postgres database, for example
  `postgresql+psycopg2://user:password@localhost:5432/metrics_db`.
- `BATCH_SIZE` – how many rows to read at once when ingesting CSV files.
  Increasing this value can improve throughput at the cost of higher
  memory usage.

## Quick start

1. Create and activate a virtual environment:

    ```bash
    python -m venv .venv
    source .venv/bin/activate  # on Windows: .venv\Scripts\activate
    ```

2. Install the dependencies:

    ```bash
    pip install -r requirements.txt
    ```

3. Create a PostgreSQL database and update your `.env` file.  If you do not
   have Postgres locally, run `docker-compose up db` to spin up a test
   instance.

4. Run the loader to ingest a CSV file.  For example:

    ```bash
    python -m etl_metrics_api.loader data/metrics.csv
    ```

5. Start the API server:

    ```bash
    uvicorn etl_metrics_api.main:app --reload
    ```

Then navigate to `http://localhost:8000/metrics?period=day` to fetch daily
aggregates.  Change the `period` query parameter to `week` for weekly sums.

## Development

For a fully reproducible environment you can use Docker Compose.  The
`docker-compose.yml` file defines two services: `db` (Postgres) and `api`
(the FastAPI app).  To start everything together, run:

```bash
docker-compose up --build
```

This command builds the API image, starts the Postgres container and binds
the API to port 8000 on your localhost.

## Testing and CI

Unit tests are located in `etl_metrics_api/tests`.  To run them locally, install
`pytest` (already included in `requirements.txt`) and run:

```bash
pytest
```

The GitHub Actions workflow will automatically run a linter (flake8) and the
tests whenever you push changes.  You can find the definition in
`.github/workflows/ci.yml`.

## License

This project is provided “as is” without warranty of any kind.  Feel free
to modify and reuse it for your own learning or production use.