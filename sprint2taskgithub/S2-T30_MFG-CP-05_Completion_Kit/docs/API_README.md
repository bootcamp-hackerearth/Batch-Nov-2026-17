# MFG-CP-05 – Condition Monitoring API

## Overview
The application exposes REST APIs for manufacturing assets, sensor readings, alerts, failures, and sensor health. The exact business rules and response schemas are implemented by the existing Sprint 2 application.

## Local setup
1. Create and activate a virtual environment.
2. Install the project's `requirements.txt`.
3. Copy `.env.example` to `.env`.
4. Set `SECRET_KEY` and `DATABASE_URL` in `.env`.
5. Create the configured MySQL database if it does not exist.
6. Run migrations:
   ```bash
   python -m flask --app run.py db upgrade
   ```
7. Start the API using the project's configured entry point, for example:
   ```bash
   python run.py
   ```

## Migration workflow
```bash
python -m flask --app run.py db init       # first time only
python -m flask --app run.py db migrate -m "initial schema"
python -m flask --app run.py db upgrade
python -m flask --app run.py db current
python -m flask --app run.py db history
```
Review generated migration scripts before applying them. Import all model modules before Alembic reads metadata.

## API endpoints
The Postman collection contains these eight core operations. Confirm exact route registration and request schemas with `python -m flask --app run.py routes`.

| # | Method | Path | Purpose |
|---|---|---|---|
| 1 | GET | `/api/v1/health` | Service health check (adjust if your project uses another path) |
| 2 | GET | `/api/v1/assets` | List assets |
| 3 | GET | `/api/v1/assets/{asset_id}/health` | Get health for an asset |
| 4 | POST | `/api/v1/readings` | Submit a sensor reading |
| 5 | GET | `/api/v1/alerts` | List alerts |
| 6 | POST | `/api/v1/alerts/{alert_id}/confirm` | Confirm an alert |
| 7 | POST | `/api/v1/alerts/{alert_id}/false-alarm` | Mark an alert as false alarm |
| 8 | GET | `/api/v1/health/sensors` | List sensor health |

Some existing projects use a different path for sensor health or false-alarm actions. Update the Postman URLs to match the actual URL map.

## Postman
Import `postman/MFG-CP-05_S2-T30.postman_collection.json`, set `baseUrl`, and run requests against the local server. Example JSON bodies are illustrative; use the exact required fields from your route validators.

## Security
- `.env` contains local secrets and must never be committed.
- `.env.example` documents required variable names with placeholders.
- `SECRET_KEY` and `DATABASE_URL` are read from environment variables.
- Do not expose database credentials in screenshots, README files, or Postman exports.

## Verification
```bash
python -m flask --app run.py routes
python -m flask --app run.py db current
pytest -v
```
In MySQL Workbench, select the configured database and run `SHOW TABLES;`. Verify all expected model tables and `alembic_version`.
