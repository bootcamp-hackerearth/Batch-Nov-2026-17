# Condition Alerts API (MFG-CP-05)

A small Flask API that reads stored sensor readings from MySQL, applies a **threshold rule** and a
**trend rule**, creates alerts, turns confirmed alerts into work orders, and shows asset health.
No model training, no live sensors, no simulator: all data comes from the provided MySQL dataset.

## 1. Set-up (Windows, VS Code, MySQL 8 + Workbench)

Run every command from the project folder (the one that contains `wsgi.py`).

**1. Install the packages**
```powershell
pip install -r requirements.txt
```

**2. Load the provided dataset** (creates the database `condition_db` with 5 tables and all the data)
- Workbench: **Server -> Data Import -> Import from Self-Contained File**, choose `sql/dataset.sql`, **Start Import**.
- or command line: `mysql -u root -p < sql/dataset.sql`

The script drops and recreates `condition_db`, so keep nothing else in it.

**3. Create your `.env`**
```powershell
copy .env.example .env
```
Open `.env` and put your MySQL password in `DATABASE_URL`. Special characters must be encoded
(`@` -> `%40`, `#` -> `%23`, `/` -> `%2F`): for the password `apple@234` write `apple%40234`.
```
DATABASE_URL=mysql+pymysql://root:apple%40234@localhost:3306/condition_db
```

**4. Create the two tables the application owns (`alert`, `work_order`)**
```powershell
python -m flask --app wsgi db upgrade
```

**5. Start the API**
```powershell
python -m flask --app wsgi run
```
It listens on http://127.0.0.1:5000. Open http://127.0.0.1:5000/api/assets to check.

### Alternative: start from an empty database (checks the migration)
```sql
CREATE DATABASE condition_db CHARACTER SET utf8mb4;
```
```powershell
python -m flask --app wsgi db upgrade      # creates all 7 tables
python -m flask --app wsgi load-data       # loads the rows of sql/dataset.sql into them
```

## 2. Try it

Create the alerts by running the rules over the whole data period (second terminal):
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/rules/run -ContentType "application/json" -Body '{"from":"2026-06-01T00:00:00","to":"2026-06-30T10:00:00"}'
```
Expected: `alerts_created 3`, `invalid_readings 2`. Then open `/api/alerts`, `/api/assets`, `/api/health/sensors`
and `/api/report/detection` in the browser. To start again: `python -m flask --app wsgi clear-alerts`.

**Postman:** import `postman/condition-alerts.postman_collection.json` (32 requests) and run it.
Run `clear-alerts` first for a clean start.

## Web pages (Sprint 3)

Start the API with `python -m flask --app main run`, then open http://127.0.0.1:5000/.
The pages are `/assets`, `/alerts`, `/work-orders`, `/sensor-health` and `/detection-summary`.
They are served by the same Flask app and read their data from the API with `fetch()`.
Bootstrap 5 is loaded from a CDN, so the browser needs internet access.

## 3. Endpoints

| Method and path | Success | Errors |
|---|---|---|
| `POST /api/rules/run` `{from, to}` | 200 `{alerts_created, invalid_readings}` | 400 missing or bad date, 422 `from` after `to` |
| `GET /api/assets` | 200 `[{asset_id, ..., health: ok / watch / silent}]` | |
| `POST /api/assets` (extra) | 201 the new asset | 400 invalid or missing field, 409 id already exists |
| `GET /api/assets/{id}` (extra) | 200 the asset, with `protected` | 404 unknown asset |
| `PATCH /api/assets/{id}` (extra) | 200 the updated asset | 400 invalid value, 404, 409 protected |
| `DELETE /api/assets/{id}` (extra) | 204 no content | 404, 409 protected |
| `GET /api/assets/{id}/readings?indicator=&from=&to=` | 200 `[{reading_time, value}]` | 404 unknown asset, 400 bad indicator or dates |
| `GET /api/alerts?status=` | 200 `[alert]` (`open`, `confirmed`, `false_alarm`) | 400 unknown status |
| `POST /api/alerts/{id}/confirm` | 201 `{work_order_id, priority, due_by}` | 404 unknown alert, 409 not open |
| `POST /api/alerts/{id}/false-alarm` `{reason}` | 200 `{status: "false_alarm"}` | 404 unknown alert, 422 empty reason, 409 not open |
| `GET /api/health/sensors` | 200 `[{sensor_id, last_reading_time, status: ok / silent}]` | |
| `GET /api/report/detection` | 200 `{failures, detected, alerts_per_asset_per_week}` | |

Every error has the same shape: `{"error": {"code": "...", "message": "..."}}`.

### Asset CRUD (extra, in `app/crud.py`)

Create, read, update and delete assets. **Safety rule:** an asset that has sensors, failure records, alerts
or work orders is *protected* and cannot be changed or deleted (409). All provided assets are protected;
a newly created asset has no attached data, so it can be edited and deleted freely, and nothing else is ever touched.
Asset ids are stored in capitals, `asset_id` cannot be changed, and a new asset shows as `silent` in
`GET /api/assets` because it has no sensors (BR-04).

Demo (PowerShell):
```powershell
$u = "http://127.0.0.1:5000/api/assets"
Invoke-RestMethod -Method Post  -Uri $u -ContentType "application/json" -Body '{"asset_id":"A-900","name":"Demo pump","asset_class":"II","criticality":"B","zone":"Zone 9"}'
Invoke-RestMethod -Uri "$u/A-900"
Invoke-RestMethod -Method Patch -Uri "$u/A-900" -ContentType "application/json" -Body '{"name":"Demo pump v2"}'
Invoke-RestMethod -Method Delete -Uri "$u/A-900"
Invoke-RestMethod -Method Delete -Uri "$u/A-101"      # refused: 409, A-101 has sensors, failures and alerts
```
Delete any demo asset afterwards: a leftover asset changes the alerts-per-asset figure of the detection summary.

## 4. The rules

| Rule | What it does |
|---|---|
| Invalid readings (R-07) | NULL or outside the physical range (vibration 0 to 100, temperature -20 to 150, current 0 to 500) are excluded from every rule and counted |
| Threshold (R-01, R-02) | 3 valid readings in a row strictly above the limit, 10 minutes apart. Limits come from the `threshold` table (vibration 7.1 class II, 4.5 class I; temperature 85). Current has no limit |
| Trend (R-03) | mean of the last 6 valid readings (1 hour) > 1.3 x mean of the 144 before them (24 hours) |
| One open alert (R-05) | no new alert for an asset and indicator while one is open. Threshold runs first, then trend |
| Work order (R-06) | criticality A = P1 due in 24 h, B = P2 in 72 h, C = P3 in 168 h |
| Silent sensor (R-04) | latest valid reading at or before `AS_OF_TIME` is more than 30 minutes old (or missing) |
| Asset health | `silent` if any sensor is silent, else `watch` if an alert is open, else `ok` |
| Detection (R-08) | a failure is detected if an alert for the asset was raised in the 14 days before it |

## 5. Design decisions

1. **`raised_at` is the time of the reading that completed the pattern** (the 3rd reading for a threshold alert, the last of the 6 for a trend alert), not the clock time. The rules run on historical data, and the detection summary needs `raised_at` in June.
2. **`first_reading_time`**: the first of the 3 readings (threshold) or the first of the 6 (trend).
3. **A missing or invalid reading breaks a threshold run** (BRD R-02: no gap in time).
4. **The trend rule is checked at every reading in the requested range**, using up to 25 hours of earlier readings as history. Over the whole month this also finds a trend on A-201 (28 June), where vibration settles at about 1.9 against 1.46 the day before. The TDD does not list it, but it follows the rule.
5. **Limits come from the `threshold` table**; the values in `.env` are only a fallback.
6. **Health uses the latest valid reading**, so a NULL as the newest reading does not make a sensor look alive.
7. **All alerts count in the detection summary**, whatever their status. Weeks in the data period = calendar days with data / 7 (30 / 7).
8. **Migration**: `0001` creates only the tables that are missing, so it works after loading `sql/dataset.sql` and on an empty database.
9. **Asset CRUD (extra)**: assets with attached data are protected (409), so only newly created assets can be changed or deleted; no provided table is altered.
10. **Errors**: malformed input is 400; 422 only for a reversed range in `rules/run` and an empty false-alarm reason.

## 6. Tests

```powershell
python -m pytest
```
- `test_acceptance.py`: T-01 to T-10 with the values from the BRD and TDD (in-memory SQLite, no MySQL needed)
- `test_rules.py`: edge cases of both rules
- `test_api.py`: every endpoint, success and every error code
- `test_crud.py`: asset create, read, update, delete and the protection of existing data
- `test_dataset.py`: checks on the real MySQL dataset (A-101 alert at 08:00, A-102 trend, invalid readings, silent `S-A202-TMP`, detection 2 of 5, CRUD leaves the provided data unchanged). **Skipped automatically if the dataset is not loaded.** It deletes all alerts and work orders before and after each test.

Traceability: `docs/traceability.md`. Hand check of one asset: `docs/hand_check_A-101.md`.

## 7. Project layout

```
app/            __init__.py (create_app, commands)  models.py  data.py  rules.py
                alerts.py  health.py  report.py  routes.py  crud.py  errors.py  extensions.py
migrations/     Flask-Migrate (0001 = the 7 tables)
sql/dataset.sql the provided dataset
tests/          pytest   postman/  Postman collection   docs/  traceability + hand check
config.py       settings read from .env      wsgi.py  entry point
```

## 8. Problems

| Message | Fix |
|---|---|
| `Access denied for user 'root'` | wrong password in `.env`, or special characters not encoded |
| `Can't connect to MySQL server` | the MySQL84 service is not running |
| `Unknown database 'condition_db'` | step 2 (loading the dataset) was not done |
| `Table 'condition_db.alert' doesn't exist` | step 4 (`db upgrade`) was not done |
| `No module named 'app'` | you are not in the folder that contains `wsgi.py` |



Before                                    	After
python -m flask --app wsgi db upgrade	    python -m flask db upgrade
python -m flask --app wsgi run	            python -m flask run
python -m flask --app wsgi load-data      	python -m flask load-data
python -m flask --app wsgi clear-alerts	    python -m flask clear-alerts