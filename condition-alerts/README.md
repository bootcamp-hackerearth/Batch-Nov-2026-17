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

   Revision 0001 validates the five reference tables before adopting an
   unversioned database. If validation fails, keep the existing data and
   investigate the reported columns or constraints. Do not reimport the
   destructive dataset script into an active project database.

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
requested period using valid readings. A trend candidate needs at least
150 valid readings within the selected period (144 baseline + 6 recent).
A shorter window may therefore produce no trend alert. Earlier stored
history is used for episode deduplication. Overlapping threshold and trend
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
tables. Revision 0001 now checks required columns, types, nullability,
primary and foreign keys, the sensor/time unique constraint, and MySQL
auto-increment columns before adopting a pre-existing reference schema.
An incompatible schema causes migration failure without modifying the
reference data. The expected table definitions and revision IDs have
not changed. A database already upgraded to 0002 does not need to
reapply 0001; use the normal schema check on the existing database.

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

The corrected Sprint 2 snapshot was tested again using isolated SQLite and dedicated MySQL test databases:

| Test | Result |
|---|---|
| Automated pytest | 68 passed, 0 failed, 0 skipped |
| T-01 to T-10 acceptance scenarios | Passed |
| Clean migration upgrade/downgrade | Passed |
| Adoption of populated official reference data | Passed |
| Invalid existing reference schema | Four regression cases correctly rejected |
| Postman collection | 22 requests, 44 assertions passed; 0 failures (MySQL test database) |
| Actual MySQL 8 verification of this correction | Passed |

The corrected revision passed the complete SQLite and MySQL test suite. The earlier Day 3 results above are historical.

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
MySQL rule execution completed in 1.691 seconds (target: under 10 seconds). All tested GET endpoints responded within one second; the slowest took 0.164 seconds.

SQL verification queries are available in `sql/review_queries.sql`.

### BRD requirement traceability matrix

| Requirement | Description | Test coverage | Status |
|---|---|---|---|
| BR-01 | Asset-class vibration and temperature limits from threshold table | T-01; test_threshold_table_authority; test_expected_official_events | Passed |
| BR-02 | Three consecutive readings above the applicable threshold | T-01, T-02, T-03, T-04; test_gap_and_invalid_break_streak | Passed |
| BR-03 | Exactly one work order on confirmation, with due time by criticality | T-08, T-09; test_atomic_rollback | Passed |
| BR-04 | Assets with silent sensors never appear healthy | T-07; test_r04_silent_takes_precedence_over_watch; test_silence | Passed |

| Functional requirement | Acceptance test coverage |
|---|---|
| F-01: Read and validate readings | T-04 |
| F-02: Threshold rule | T-01, T-02, T-03, T-04 |
| F-03: Trend rule | T-05, T-06 |
| F-04: Alert review | T-09; test_review_and_overlap_then_new_problem; test_errors |
| F-05: Work order | T-08, T-09 |
| F-06: Sensor and asset health | T-07 |
| F-07: Detection summary | T-10 |

All ten acceptance scenarios passed in the complete SQLite and MySQL test run.

### Official dataset hand-check

The official SQL file is unchanged. Calculations below use the raw
readings rather than the application's output:

| Asset | Trigger time (UTC) | Hand-check | Result |
|---|---|---|---|
| A-101 | 12 June 2026, 08:20 | Class II limit 7.1; readings 7.4, 7.6, 7.8 at 08:00, 08:10, 08:20 | Threshold alert |
| A-102 | 27 June 2026, 14:20 | Previous 144 mean 2.766215; 1.3 × mean = 3.596080; last 6 mean 3.665833 | Trend alert |
| A-201 | 28 June 2026, 22:20 | Previous 144 mean 1.457646; 1.3 × mean = 1.894940; last 6 mean 1.914500 | Trend alert |

The overlapping A-101 trend is merged with its threshold event. The
A-203 vibration reading of -1 (18 June, 12:00) and A-201 temperature
NULL (22 June, 06:00) account for the two invalid readings. S-A202-TMP
last reported on 30 June at 09:20, 40 minutes before the as-of time.

The A-101 and A-102 alerts are within 14 days before their respective
recorded failures. The A-201 alert is later than its failure; A-103 and
A-202 have no qualifying alert. Thus 2 of 5 failures are detected.
The data period is approximately 4.202381 weeks including the final
10-minute sample interval, so 3 / (6 × 4.202381) = 0.11898 alerts
per asset per week. These calculations match the automated dataset
test and the verified API responses.