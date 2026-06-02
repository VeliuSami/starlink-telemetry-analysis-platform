# Satellite Telemetry Analysis Platform

A full stack telemetry analysis platform modeled after always-on satellite networks such as SpaceX Starlink. The system ingests simulated satellite telemetry, stores historical observations in PostgreSQL, trains PyTorch anomaly models, serves prediction results through a C#/.NET API, and visualizes trends in React and Grafana.

## Stack

- **Backend:** C#/.NET 8 Minimal API, Npgsql, Dapper
- **Data + ML:** Python, Pandas, SciPy, PyTorch, Jupyter
- **Frontend:** React, TypeScript, Vite
- **Storage:** PostgreSQL
- **Observability:** Grafana dashboards
- **DevOps:** Docker Compose, GitHub Actions CI

## Architecture

```text
Telemetry simulator -> Python ingestion -> PostgreSQL
                                      -> PyTorch anomaly scoring
PostgreSQL -> .NET API -> React dashboard
PostgreSQL -> Grafana dashboards
```

## Quick Start

1. Copy environment defaults:

   ```bash
   cp .env.example .env
   ```

2. Start the platform:

   ```bash
   docker compose up --build
   ```

3. Open the services:

   - React dashboard: http://localhost:5173
   - .NET API health: http://localhost:8080/health
   - Grafana: http://localhost:3000
   - PostgreSQL: localhost:5432

4. Seed telemetry and run ML scoring:

   ```bash
   cd python
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   python -m telemetry_platform.simulate --rows 5000
   python -m telemetry_platform.train
   ```

## Core Workflows

- **Ingestion:** `telemetry_platform.simulate` generates satellite events with latency, packet loss, power, temperature, and orbital metrics.
- **Analysis:** `telemetry_platform.train` trains a compact PyTorch autoencoder and writes anomaly scores back to PostgreSQL.
- **Serving:** `Telemetry.Api` exposes historical telemetry, aggregate health, and latest anomaly predictions.
- **Visualization:** React provides the operator UI; Grafana connects directly to PostgreSQL for time-series analysis.

## API Endpoints

- `GET /health` - API and database readiness
- `GET /api/satellites` - satellite inventory and latest status
- `GET /api/telemetry?satelliteId=STARLINK-1001&hours=24` - recent telemetry
- `GET /api/anomalies?limit=50` - highest-risk observations
- `POST /api/predictions` - persist prediction results from ML jobs

## Repository Layout

```text
backend/Telemetry.Api      C#/.NET API
frontend                  React/Vite dashboard
python                    Python ingestion, modeling, and analysis
infra/postgres            Database schema and seed data
grafana                   Provisioned dashboards and datasource
notebooks                 Exploratory analysis notebook
.github/workflows         CI pipeline
```

## CI/CD

GitHub Actions validates:

- .NET restore/build
- Python package install and tests/import checks
- Frontend dependency install and production build

## Why This Project

This project demonstrates the full data analysis lifecycle: ingestion, storage, statistical modeling, ML inference, API serving, visualization, and automated validation. It is intentionally structured as a realistic, interview-ready platform while remaining small enough to run locally.
