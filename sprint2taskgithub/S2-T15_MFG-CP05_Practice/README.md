# S2-T15 – MFG-CP-05 GET API Practice

This is an **isolated practice/reference project**, not a drop-in replacement for your existing `condition-monitoring` application. It uses its own SQLite file (`practice.db`) and does not connect to or modify your main project database.

## Task
1. `GET /api/v1/assets/<asset_id>/health`
   - 200: `{status: ok|watch|alarm, indicators: [], open_alerts: number}`
   - 404 when asset does not exist.
2. `GET /api/v1/alerts?status=new&asset_id=M-101`
   - 200: a JSON array of matching alerts.
   - The TDD lists no error response for this endpoint.

The TDD defines the `asset`, `window_feature`, and `alert` fields. It does **not** define the exact health-status calculation or indicator JSON structure. This sample uses a simple demonstration rule: any `new` alert means `alarm`; otherwise `ok`. It returns latest window-feature values as indicators. Confirm the desired business rule with your trainer before copying this logic into the main project.

## Run on Windows / Git Bash
```bash
cd S2-T15_MFG-CP05_Practice
python -m venv venv
source venv/Scripts/activate
# Windows PowerShell alternative: .\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python seed_demo.py
python run.py
```
Server: `http://127.0.0.1:5000`

## Postman checks
Import `postman/S2-T15.postman_collection.json`.
- Health existing asset: GET `http://127.0.0.1:5000/api/v1/assets/M-101/health` → 200
- Health missing asset: GET `http://127.0.0.1:5000/api/v1/assets/UNKNOWN/health` → 404
- Alerts by status: GET `http://127.0.0.1:5000/api/v1/alerts?status=new` → 200
- Alerts by status and asset: GET `http://127.0.0.1:5000/api/v1/alerts?status=new&asset_id=M-101` → 200
- Alerts with no matches: GET `http://127.0.0.1:5000/api/v1/alerts?status=confirmed&asset_id=M-101` → 200 and `[]`

## Tests
```bash
pytest -q
```

## Integrating into your actual MFG-CP-05 project
Do not copy this practice database or overwrite your existing project files. First inspect your current models and API blueprint structure. Port the two query patterns into the existing project using its current SQLAlchemy models/session and register routes in the existing blueprint. Reuse the project's existing health calculation/service if one exists. Keep the current project database URL unchanged.
