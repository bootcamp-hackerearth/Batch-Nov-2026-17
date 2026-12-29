# MFG-CP-05 - Predictive Maintenance & Condition Monitoring

## Project Overview

This project is a condition monitoring backend developed using Flask and
MySQL. It analyses stored sensor readings using threshold and trend rules,
generates alerts, creates maintenance work orders and provides asset health
and failure detection reports.

The project uses the provided MySQL dataset and follows the revised
BRD, TDD and problem statement. No machine learning model is used.

## Technologies Used

- Python 3.11
- Flask
- MySQL 8
- SQLAlchemy
- Flask-Migrate
- Pytest
- Postman

## Project Structure

```text
condition-alerts/
├── app/
├── migrations/
├── postman/
├── sql/
├── tests/
├── tools/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup and Installation

1. For a new installation, import `sql/dataset.sql` into MySQL Workbench.

   Note: The script drops and recreates `condition_db`.
   Back up any existing data before importing. Skip the import if the
   project database is already set up.

2. Create a MySQL user and grant access to `condition_db`.

3. Create and activate the virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Configure the database connection:

   ```powershell
   python tools/setup_env.py
   ```

6. Apply database migrations:

   ```powershell
   flask --app app db upgrade
   ```

7. Start the application:

   ```powershell
   flask --app app run
   ```

The API runs at `http://localhost:5000`.

Database credentials are stored in `.env`, which is excluded from Git.

## Database

The application uses seven tables:

| Table | Description |
|---|---|
| asset | Equipment details |
| sensor | Sensor information |
| sensor_reading | Stored sensor readings |
| threshold | Approved threshold limits |
| failure_record | Recorded equipment failures |
| alert | Generated condition alerts |
| work_order | Maintenance work orders |

The provided dataset contains 6 assets, 18 sensors, 76,245 readings,
3 threshold records and 5 failure records.

## API Endpoints

| Method | Endpoint | Input | Success |
|---|---|---|---|
| POST | /api/rules/run | JSON from, to | 200, created and invalid counts |
| GET | /api/assets | None | 200, asset health list |
| GET | /api/assets/{asset_id}/readings | indicator, from, to | 200, valid readings |
| GET | /api/alerts | status (optional) | 200, alert list |
| POST | /api/alerts/{alert_id}/confirm | None | 201, order ID, priority, due date |
| POST | /api/alerts/{alert_id}/false-alarm | JSON reason | 200, status |
| GET | /api/health/sensors | None | 200, sensor health list |
| GET | /api/report/detection | None | 200, detection summary |

Routes are grouped into five Flask blueprints: assets, rules, alerts,
health and report. All use the /api prefix and the same JSON error format:

```json
{"error": {"message": "Unknown indicator", "field": "indicator"}}
```

- 400: invalid input; 404: unknown resource; 409: alert already reviewed;
  422: reversed date range or invalid rejection reason.
- Timestamps accept ISO datetimes, with or without a UTC offset. Ranges
  include both endpoints. Responses use UTC (YYYY-MM-DD HH:MM:SS).
- Alert status defaults to open; confirmed and false_alarm are also accepted.
- Rejection requires a reason of 1–200 characters after trimming.
- CORS allows only the origins configured in .env.

### Example Rule Execution

POST `/api/rules/run`

```json
{
    "from": "2026-06-01T00:00:00",
    "to": "2026-06-30T10:00:00"
}
```

## Business Rules

- Threshold alerts are generated when three consecutive readings
  exceed the database threshold, with no gaps between readings.
- Trend alerts compare the last six valid readings with the
  preceding 144 valid readings using a factor of 1.3.
- Invalid and NULL readings are counted and excluded from detection.
- Only one open alert is allowed per asset and indicator.
- Confirming an alert creates exactly one work order.
- Work order deadlines are based on asset criticality:
  P1 - 24 hours, P2 - 72 hours, P3 - 168 hours.
- Sensors are marked silent when their latest reading is more than
  30 minutes before the configured as-of time.
- Silent status takes priority over watch status.
- Failure detection uses alerts raised within the 14 days before
  a recorded failure.

### Design Decisions

Threshold limits are retrieved directly from the database as specified
in the BRD. Invalid readings and time gaps reset the threshold streak.

Trend detection evaluates each eligible historical timestamp in the
requested period using valid readings. Overlapping threshold and trend
events are treated as one problem, with threshold taking priority.
Stored history also prevents the same episode from being raised again
after review, even when the requested date range changes.

The first reading time and alert generation time are stored separately.
For threshold alerts, the alert is raised at the third qualifying reading,
not the first. Work order deadlines are calculated from the actual UTC
confirmation time. Sensor health uses the time of the last arrival even
if its value is invalid; the default as-of time is June 30, 2026, 10:00 UTC.

The detection report counts each failure once for an alert in the 14 days
before failure, excluding the failure timestamp itself. All alert statuses
count. The weekly alert rate uses the dataset duration plus the final
10-minute sample interval.

### Transactions and SQL

Rules and alert reviews lock the asset before alert rows. Keeping a
consistent lock order helps prevent conflicts between simultaneous requests.
Confirmation inserts the work order and updates the alert in one transaction;
rollback leaves neither a partial order nor a confirmed alert. The unique
work_order.alert_id constraint also prevents duplicate orders.

The sensor/time index supports reading range queries. The asset/time alert
index supports the 14-day failure lookup, and EXISTS avoids counting a
failure more than once. LEFT JOIN keeps sensors with no readings in health
checks. Run the EXPLAIN queries in sql/review_queries.sql to inspect the
actual MySQL execution plans.

Migrations 0001 and 0002 define the supplied schema and the two additional
tables. They are unchanged by the code quality refactor.

## Testing

Run automated tests:

```powershell
python -m pytest -q
```

For full MySQL testing, create two separate databases:

- `condition_db_unit_test`
- `condition_db_test`

Grant the project user access to both databases.

Keep the unit-test database empty. Prepare the test dataset using:

```powershell
python tools/prepare_test_dataset.py
python tools/setup_env.py --with-tests
```

Import `evidence/condition_db_test.sql` into MySQL Workbench.
Apply migrations to the dataset test database:

```powershell
$env:DATABASE_URL = python -c "from dotenv import dotenv_values; print(dotenv_values('.env')['MYSQL_TEST_DATABASE_URL'])"
python -m flask --app app db upgrade
Remove-Item Env:DATABASE_URL
python -m pytest -q
```

Use the separate test databases to avoid modifying project records.

Import the Postman collection from the `postman/` folder and run it
against a separate demo database containing the official dataset with
empty alert and work order tables. Review requests change database state.

### Day 3 Test Results (before code quality refactor)

| Test | Result |
|---|---|
| Automated tests | 58 passed |
| Postman requests | 22 executed |
| Postman assertions | 44 passed |
| Acceptance tests T-01 to T-10 | Passed |
| MySQL migration tests | Passed |
| Rule execution time | 4.697 seconds |

### Code Quality and Regression Testing

The refactor separates the threshold, trend and episode-merging functions.
It adds tests for silent-over-watch priority, duplicate open alerts across
separate episodes, and the eight-endpoint API contract.

Run formatting and lint checks with development tools:

```powershell
python -m pip install black flake8
python -m black --check app tests tools
python -m flake8 app tests tools --max-line-length=88 --extend-ignore=E203
```

The updated snapshot passed 40 automated tests using SQLite, with two
MySQL-specific tests skipped. Re-run with the dedicated MySQL test
databases configured, and run the Postman collection before merging.

## Results

The initial rule execution on the provided dataset produces:

| Metric | Result |
|---|---|
| Threshold alerts | 1 |
| Trend alerts | 2 |
| Invalid readings | 2 |
| Recorded failures | 5 |
| Detected failures | 2 |
| Alerts per asset per week | 0.11898 |

Repeated rule execution does not create duplicate alerts.
All tested GET endpoints respond within one second.

SQL verification queries are available in `sql/review_queries.sql`.
## Supplemental demo CRUD (optional Sprint 2 extension)

The original eight TDD endpoints, rule implementation, database migrations,
SQL dataset, thresholds and configuration remain unchanged. The supplemental
routes are implemented in `app/crud.py`. The reserved `DEMO-` asset namespace
is for temporary demonstration records only. The original six assets and all
non-DEMO assets are read-only through the new write APIs. Do not use DEMO-
IDs for real plant assets.

### Additional API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/assets | Create a demo asset |
| GET | /api/assets/{asset_id} | Read asset details |
| PUT | /api/assets/{asset_id} | Update a demo asset |
| DELETE | /api/assets/{asset_id} | Remove a demo asset and its related demonstration data |
| GET | /api/sensors?asset_id={asset_id} | List sensors (asset filter optional) |
| POST | /api/sensors | Register a sensor for a demo asset |
| GET | /api/sensors/{sensor_id} | Read a sensor |
| PUT | /api/sensors/{sensor_id} | Change an unused sensor's indicator/unit |
| DELETE | /api/sensors/{sensor_id} | Remove demo sensor and readings before alert history exists |
| GET | /api/readings?sensor_id={sensor_id} | List stored readings for one sensor |
| POST | /api/readings | Create a reading or atomic batch for a demo sensor |
| GET | /api/readings/{reading_id} | Read one stored reading |
| PUT | /api/readings/{reading_id} | Update a demo reading |
| DELETE | /api/readings/{reading_id} | Delete a demo reading |

The existing GET /api/assets and GET /api/assets/{asset_id}/readings remain
exactly as documented in the TDD. IDs and sensor ownership are immutable.
One sensor per indicator is permitted for each demo asset. The API generates
DEMO- IDs if asset_id or sensor_id is omitted, or accepts an explicit
uppercase DEMO- ID up to 20 characters. Use `mm/s`, `deg C` and `A` for the
three respective indicators. Read operations also support the official data.

Create asset (POST /api/assets):

```json
{"asset_id":"DEMO-PUMP","name":"Demo pump","asset_class":"II","criticality":"A","zone":"Demo"}
```

Create sensor (POST /api/sensors):

```json
{"asset_id":"DEMO-PUMP","indicator":"vibration_rms","unit":"mm/s"}
```

Copy the returned sensor_id to POST /api/readings. The single-reading form is:

```json
{"sensor_id":"DEMO-REPLACE-ME","reading_time":"2026-07-01T00:00:00","value":8}
```

The same endpoint accepts a `readings` array of 1–500 objects containing
reading_time and value instead of a single reading. This enables historical
current-trend demonstrations without manually entering 150 requests. Each batch
is validated and committed atomically. Readings accept finite numeric values
in the specified physical ranges, at most three decimal places, and UTC
10-minute timestamps. A duplicate sensor/time returns 409.

No CRUD endpoint runs rule detection automatically. No threshold write endpoint
is added. Perform reading edits or deletes before manually running the rules.
Once an alert exists for a demo indicator, further reading writes and sensor
deletes for that indicator are blocked (409) to avoid rewriting alert evidence.
Changing a sensor indicator also requires no existing readings and no conflicting
sensor. Asset class and criticality changes are blocked once alerts exist.
The final DELETE asset is the explicit cleanup operation and is still allowed
for the demo asset after alert review.

### Postman: demo sequence

Import both collections from `postman/`:

- `condition-alerts.postman_collection.json`: the original 22 acceptance requests,
  grouped into folders in their original order. Run only on a disposable,
  freshly prepared official dataset with empty alert/work_order tables.
- `demo-crud.postman_collection.json`: the repeatable 44-request supplemental
  CRUD demonstration. Run this collection for the new asset demo. It does not
  depend on running the acceptance collection first.

In VS Code, start the backend using `python -m flask --app app run`.
Prefer a dedicated test/demo database with the official dataset already loaded
and migrations applied. Do not reimport the destructive dataset SQL merely to
apply this code update. Run the demo collection from top to bottom, one iteration:

1. Capture the pre-demo asset, sensor, alert and reporting responses.
2. Create and update a temporary asset; verify the original asset is protected.
3. Register, read, update and delete sensors; retain the three demo indicators.
4. Create, read, update and delete a sample reading; test validation.
5. Store the three detection scenarios without automatically creating alerts.
6. Manually call the existing /api/rules/run with the July date window.
7. Confirm vibration and reject temperature using the existing review APIs.
8. Delete the temporary asset and verify the original state matches the snapshots.

The demo uses July 1–2, 2026: deliberately outside the official June data so
the rule run does not generate alerts from original readings. Because the fixed
health as-of time is June 30, the temporary July sensors may show as silent;
the demo is about alert detection and CRUD, not changing the health clock.

| Indicator | Inserted readings | Existing business rule | Expected |
|---|---|---|---|
| Vibration RMS (class II) | 8, 8, 8 mm/s at 10-minute intervals | 3 values above 7.1 | Threshold alert |
| Temperature | 90, 90, 90 deg C at 10-minute intervals | 3 values above 85 | Threshold alert |
| Current | 144 values of 10 A, then 6 of 14 A, at 10-minute intervals | 14 > 1.3 × 10 = 13 | Trend alert |

Manual rule request:

```json
{"from":"2026-07-01T00:00:00","to":"2026-07-02T00:50:00"}
```

Expected result: three alerts, zero invalid readings. Check the three alert
types in the open alerts list. Repeating the same rule run creates no additional
alerts. Current has no fixed threshold in the official dataset.

### Cleanup and preservation

The final DELETE /api/assets/{demo_asset_id} runs a single transaction. It
removes that demo asset's sensor readings, sensors, alerts and simulated work
orders, including reviewed alerts. It disconnects the circular work-order
foreign key before deletion. It refuses original assets (403), unknown assets
(404), and assets with recorded failures (409). Original dataset rows and
existing maintenance history are not reset. MySQL auto-increment counters
are not reset, so gaps in generated IDs are normal.

Expected cleanup for the supplied collection: 1 asset, 3 sensors, 156
readings, 3 alerts and 1 work order removed. If a run is interrupted, find
the generated DEMO- asset in GET /api/assets and send DELETE for that exact
temporary asset ID before retrying. Never reset the database to clean a demo.

### Verification of this extension

- Isolated SQLite: 48 pytest tests passed; 3 MySQL-only tests skipped.
- Original Postman collection: 22 requests / 44 assertions passed.
- Supplemental collection: 44 requests / 84 assertions passed twice
  consecutively against the same isolated official-data copy.
- Exact row-by-row snapshot test of all seven business tables, including
  pre-existing official alerts and a work order, passed after demo cleanup.
- Black formatting and Flake8: 0 violations.
- Run the existing MySQL test setup instructions above for live MySQL evidence.
  An additional opt-in MySQL demo cleanup test is included.
