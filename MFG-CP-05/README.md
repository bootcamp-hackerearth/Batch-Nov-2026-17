# MFG-CP-05 — Predictive Maintenance & Condition Monitoring

Integrated **Sprint 1 Python CLI** and **Sprint 2 Flask REST API + MySQL 8** implementation, aligned to the revised Problem Statement, BRD v1.1, Technical Design v1.1 and Pod 17 evaluation screenshots.

## 1. Scope — revised documents take precedence

The application reads only from the supplied MySQL project dataset. It implements F-01 through F-07 and R-01 through R-09:

- F-01: read vibration, temperature and current readings; exclude and count NULL/out-of-physical-range values.
- F-02/R-02: create one threshold alert after 3 consecutive readings above the threshold, exactly 10 minutes apart. Limits are read from `threshold`.
- F-03/R-03: scan rolling 6-reading windows against the immediately preceding 144 valid readings; alert when recent mean > 1.3 × previous mean.
- F-04: review open alerts by confirming or marking false alarm with a reason.
- F-05/R-06: one work order per confirmed alert; criticality A/B/C maps to priority P1/P2/P3 and due time 24/72/168 hours.
- F-06/R-04: sensor is silent if its latest reading at or before the configured as-of time is missing or older than 30 minutes. Asset health: silent, watch or ok.
- F-07/R-08: a failure is detected when an alert for the same asset was raised in the 14 days before the failure; show weekly alert counts.

**Out of scope:** model training, machine learning, Isolation Forest, simulators, external/public datasets, live sensor feeds, OPC UA, MQTT and Kafka. These are explicitly excluded by the revised documents.

## 2. Requirements

- Python 3.11 (3.10+ should work)
- MySQL 8
- MySQL Workbench or MySQL CLI

## 3. Windows setup

Open PowerShell in the extracted `MFG-CP-05` directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set your own MySQL password. The dataset creates `condition_db`:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/condition_db
CORS_ORIGINS=*
AS_OF_TIME=2026-06-30T10:00:00
```

Never commit `.env` or a real password.

## 4. Load the supplied dataset

For a **brand-new local database**, execute `database/MFG-CP-05_condition_dataset.sql` once in MySQL Workbench or use:

```powershell
mysql -u root -p < database/MFG-CP-05_condition_dataset.sql
```

The original file begins with `DROP DATABASE IF EXISTS condition_db`; it is destructive. Do not run it against a database containing work you need to keep.

If the five source tables already exist but are empty, execute `database/IMPORT_DATA_ONLY_existing_db.sql` after selecting `condition_db`. It imports source data without dropping the database or tables.

Verify source-table counts:

```sql
USE condition_db;
SELECT COUNT(*) AS assets FROM asset;
SELECT COUNT(*) AS sensors FROM sensor;
SELECT COUNT(*) AS thresholds FROM threshold;
SELECT COUNT(*) AS failures FROM failure_record;
SELECT COUNT(*) AS readings FROM sensor_reading;
```

Expected counts from the supplied dataset header: **6 assets, 18 sensors, 3 thresholds, 5 failure records and 76,245 readings**.

## 5. Create application tables and start the API

The supplied SQL creates five source tables. The project migration creates `alert` and `work_order` (seven tables total):

```powershell
flask --app run_api db upgrade
python run_api.py
```

API base URL: `http://127.0.0.1:5000`. Check `GET http://127.0.0.1:5000/health` first. Both `/api/...` (as specified in the TDD) and `/api/v1/...` (Postman compatibility) are registered.

## 6. Sprint 1 CLI

In a second PowerShell window, activate the same environment and run:

```powershell
python run_cli.py
```

Menu options cover asset listing, readings/time-window checks, threshold and trend rule runs, alert review, work-order confirmation, false-alarm reason, sensor/asset health, detection summary, CSV export/import and CLI history. The CLI uses the same SQLAlchemy models and service layer as the API. CSV import/export demonstrates Python file handling; MySQL remains the authoritative source of project readings.

## 7. Sprint 2 API — eight evaluator endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/rules/run` | Run threshold and trend rules; optional JSON `{"from":"2026-06-01T00:00:00","to":"2026-06-30T23:50:00"}` |
| GET | `/api/assets` | List assets with `ok`, `watch` or `silent` health |
| GET | `/api/assets/{asset_id}/readings?indicator=vibration_rms&from=2026-06-01T00:00:00&to=2026-06-02T00:00:00` | Readings for an asset and time window |
| GET | `/api/alerts?status=open` | List alerts (`open`, `confirmed`, `false_alarm`, `all`) |
| POST | `/api/alerts/{alert_id}/confirm` | Confirm an open alert and create one work order |
| POST | `/api/alerts/{alert_id}/false-alarm` | Mark false alarm; JSON `{"reason":"Inspection found no fault"}` |
| GET | `/api/health/sensors` | Sensor and asset health at configured as-of time; optional `?as_of=...` |
| GET | `/api/report/detection` | 14-day failure detection and alerts per asset/week |

### API access

The local project API does not require an API key or role headers. Send requests directly to the endpoints. `/health` remains a public database-readiness check.

### Important responses

- Rule run: `200` with `alerts_created` and `invalid_readings`.
- Reversed rule/readings time range: `422`.
- Invalid/missing query values or unknown alert status: `400`.
- Unknown asset/alert: `404`.
- Confirming an already confirmed/closed alert: `409`.
- Empty false-alarm reason: `422`; rejecting a non-open alert: `409`.
- Successful confirmation: `201`, including `work_order_id`, `priority` (`P1`/`P2`/`P3`) and `due_by`.

Example rule run in PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/rules/run -ContentType 'application/json' -Body '{"from":"2026-06-01T00:00:00","to":"2026-06-30T23:50:00"}'
```

Example readings query:

```text
http://127.0.0.1:5000/api/assets/A-101/readings?indicator=vibration_rms&from=2026-06-12T00:00:00&to=2026-06-13T00:00:00
```

## 8. Postman

Import `postman/MFG-CP-05.postman_collection.json`. Set `baseUrl` to `http://127.0.0.1:5000` (do not append `/api`). The collection calls `/api/v1/...`, which maps to the same endpoints. Run **Run rules** first, then **List open alerts**. Copy a real `alert_id` into the `alertId` collection variable before testing confirm or false-alarm.

The asset-reading response remains the TDD JSON array and reports excluded invalid rows in the `X-Invalid-Readings` response header. The supplemental CRUD routes are `/api/readings` (POST/GET) and `/api/readings/{reading_id}` (GET/PUT/DELETE); use a disposable reading for the Postman CRUD demo and set the `readingId` variable from the create response. The supplied asset IDs are `A-101`, `A-102`, `A-103`, `A-201`, `A-202`, `A-203`. Sensor IDs are strings such as `S-A101-VIB`, not numeric IDs.

## 9. Tests

Install requirements and run:

```powershell
pytest -q
```

The suite covers rule boundaries, invalid readings, duplicate alerts, silent sensors, work-order due times, false-alarm validation, detection summary, API status codes, CORS, supplementary reading CRUD, CLI validators, parametrized tests and CSV import/export. Tests use an isolated test database and do not modify the provided MySQL dataset.

**Verification note:** run the command above on the target Windows/MySQL environment before submission. This build environment did not have Flask installed and could not reach the package index, so a successful pytest run or live MySQL/Postman run is not claimed here.

## 10. SQL assessment evidence

- `sql_assessment/transactions.sql`: INSERT/UPDATE/DELETE with WHERE, COMMIT, ROLLBACK and SAVEPOINT.
- `sql_assessment/report_queries.sql`: joins, COUNT/SUM/AVG, GROUP BY/HAVING, subqueries, correlated EXISTS and CTE examples.
- `docs/USER_STORIES.md`: user stories and acceptance criteria.
- `docs/SPRINT1_CARRY_OVER.md`: carry-over and Sprint 1 evidence.
- `docs/SPRINT1_MANUAL_TEST_LOG.md`: F-01 manual test log template (fill actual outcomes after execution).
- `docs/TRACEABILITY.md`: requirements-to-code/API mapping.
- `docs/EVALUATION_MATRIX_MAPPING.md`: mapping to Pod 17 evaluation criteria.
- `docs/PROJECT_BOARD.csv`: local story/acceptance checklist.
- `docs/GIT_EVIDENCE_GUIDE.md`: steps for real branch/commit/PR evidence.
- `docs/HAND_CHECK.md`: raw SQL checks for the planted dataset events.
- `docs/DEMO_SCRIPT.md`: concise reviewer walkthrough and viva prompts.

## 11. Submission evidence you must provide yourself

A ZIP can include code, tests, README, SQL and Postman assets. It cannot truthfully manufacture your Git commit/push/PR history, project-board activity, carry-over discussion, viva answers or live demonstration. Capture those from your actual GitHub/team workflow and fill the manual test log with the real results.

## 12. Sprint 3 frontend (Days 1–5)

The project now includes a Bootstrap 5 + JavaScript frontend integrated with the existing Flask API:

- `/` overview; `/assets` live asset register; `/alerts` alert review; `/work-orders` work-order list; `/health` sensor health.
- The asset page calls `GET /api/assets`.
- The alert page calls `GET /api/alerts?status=...`, supports status filtering, confirms alerts with `POST /api/alerts/{alert_id}/confirm`, and marks false alarms with a required reason.
- Alert actions update the relevant table row without a full page reload.
- Shared CSS variables provide the font stack, colour palette, responsive layout and light/dark theme.

See `docs/SPRINT3_DAYS1-5_IMPLEMENTATION.md` for the story-by-story mapping and manual verification checklist.
