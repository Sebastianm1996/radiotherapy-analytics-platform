# Radiotherapy Analytics Platform

Educational end-to-end PostgreSQL and Python project for radiotherapy workflow, dosimetry and equipment QA analytics. All data are synthetic; no clinical conclusions or treatment decisions should be drawn from them.

## Run

From the repository root:

```bash
cp .env.example .env
docker compose up -d --build
docker compose exec analytics python -m etl.generate --patients 10000
docker compose exec analytics python -m pytest -q
docker compose logs analytics
```

Open the Jupyter URL with token shown in the logs, replacing its host and port with `localhost:8889`. Open notebooks in order. PostgreSQL is available locally on port 5434, database `radiotherapy`, user `analyst`, password from `.env`. The generator replaces all existing synthetic records; do not point it at a clinical database. SQL initialization runs only on a new database volume. To stop, use `docker compose down` (retains data).

## Architecture

```mermaid
flowchart LR
 A[Python synthetic generator] --> B[(PostgreSQL)]
 B --> C[SQL views]
 C --> D[Jupyter analytics]
 C --> E[Power BI]
```

## Scope

One synthetic course and plan per patient; six machines; five years of weekday QA; simplified prescription and OAR metrics. The generator deliberately injects technique-dependent planning times, QA drift and outliers. These are assumptions, not observed effects. No DICOM, clinical constraint engine, spatial dose accumulation or real patient data. See docs and dashboards for details. The notebooks are executable examples, not precomputed results.
