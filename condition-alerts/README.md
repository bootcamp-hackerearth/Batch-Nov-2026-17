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

1. Import `sql/dataset.sql` into MySQL Workbench.

   Note: The script drops and recreates `condition_db`.
   Back up any existing data before importing.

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

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/rules/run | Execute detection rules |
| GET | /api/assets | List assets with health status |
| GET | /api/assets/{asset_id}/readings | Retrieve readings |
| GET | /api/alerts | List alerts by status |
| POST | /api/alerts/{alert_id}/confirm | Confirm alert and create work order |
| POST | /api/alerts/{alert_id}/false-alarm | Reject an alert with a reason |
| GET | /api/health/sensors | Check sensor health |
| GET | /api/report/detection | View detection summary |

The API validates inputs and returns appropriate HTTP status codes,
including 400, 404, 409 and 422.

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

Trend detection uses rolling historical readings within the requested
period. Overlapping threshold and trend events are treated as one problem,
with threshold taking priority.

The first reading time and alert generation time are stored separately.
Work order deadlines are calculated from the actual confirmation time.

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
against the official dataset with empty alert and work order tables.

### Test Results

| Test | Result |
|---|---|
| Automated tests | 58 passed |
| Postman requests | 22 executed |
| Postman assertions | 44 passed |
| Acceptance tests T-01 to T-10 | Passed |
| MySQL migration tests | Passed |
| Rule execution time | 4.697 seconds |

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