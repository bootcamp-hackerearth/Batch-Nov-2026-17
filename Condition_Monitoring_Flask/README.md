# MFG-CP-05 - Predictive Maintenance & Condition Monitoring

## Project Overview

MFG-CP-05 is a condition-monitoring backend developed using Python, Flask and MySQL. It analyses stored sensor readings using threshold and trend rules, generates condition alerts, creates maintenance work orders, and provides asset-health and failure-detection reports.

The project combines:
- **Sprint 1:** A menu-driven Python CLI application.
- **Sprint 2:** A Flask REST API backed by MySQL and SQLAlchemy.

The application uses the supplied condition-monitoring dataset. It does not connect to live sensors and does not train or use a machine-learning model.

The Flask development server returns a JSON status response at the root URL. An HTML dashboard and dashboard templates are not part of the current project scope.

## Technologies Used

- Python 3.12 (recommended for the supplied setup)
- Flask
- MySQL 8
- SQLAlchemy
- Flask-SQLAlchemy
- Flask-Migrate / Alembic
- Flask-CORS
- PyMySQL
- python-dotenv
- Pytest
- Postman

## Project Structure

```text
Condition_Monitoring_Flask/
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   ├── models.py
│   ├── logic.py
│   └── routes.py
├── migrations/
│   ├── versions/
│   │   └── 0001_create_alert_work_order.py
│   └── ...
├── sql/
│   ├── dataset.sql
│   └── dataset_original_name.sql
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_rules.py
├── docs/
│   ├── EVALUATION_AND_VIVA.md
│   └── evaluation_sql.sql
├── config.py
├── main.py
├── run.py
├── run_cli.bat
├── run_server.bat
├── run_tests.bat
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Database setup

Start MySQL Server and open MySQL Workbench.

For a new database installation:

1. Open `sql/dataset.sql` in MySQL Workbench.
2. Execute the complete SQL script.
3. The script creates and selects the database named `condition_db`.
4. The script creates and loads the five supplied dataset tables.

**Important:** `sql/dataset.sql` begins with `DROP DATABASE IF EXISTS condition_db`. It deletes and recreates that database. Back up any existing `condition_db` before executing the script. If the dataset is already loaded correctly, skip this step.

The supplied dataset contains:

| Table | Expected records |
|---|---:|
| `asset` | 6 |
| `sensor` | 18 |
| `sensor_reading` | 76,245 |
| `threshold` | 3 |
| `failure_record` | 5 |

The dataset script creates these five tables. The application-specific `alert` and `work_order` tables are created by Flask-Migrate in the next step.

Optional command-line import from the project root:

```bash
mysql -u root -p < sql/dataset.sql
```

### 2. Create and activate the virtual environment

From the project root, create the virtual environment:

```bash
py -3.12 -m venv .venv
```

Activate it in Git Bash:

```bash
source .venv/Scripts/activate
```

Or activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Configure the database connection

Create a local `.env` file by copying `.env.example`.

Git Bash:

```bash
cp .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and update the MySQL username and password for your computer.

Example:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/condition_db
AS_OF_TIME=2026-06-30 10:00:00
CONSECUTIVE_READINGS=3
TREND_FACTOR=1.3
SILENT_MINUTES=30
DETECTION_WINDOW_DAYS=14
SECRET_KEY=replace-with-a-random-secret
```

Replace `YOUR_PASSWORD` with your local MySQL password. If your MySQL root account has no password, adjust the connection URL accordingly.

Database credentials belong in `.env`. The `.env` file is excluded from Git and must not be committed.

### 4. Apply database migrations

The supplied dataset creates the five base tables. The checked-in migration creates the `alert` and `work_order` tables.

Run:

```bash
flask --app run.py db upgrade
```

The project already contains a `migrations/` folder. Do not run `flask db init` again.

Verify the database tables in MySQL Workbench:

```sql
USE condition_db;
SHOW TABLES;
```

The database should contain:

- `asset`
- `sensor`
- `sensor_reading`
- `threshold`
- `failure_record`
- `alert`
- `work_order`
- `alembic_version`

## Running the Application

### 1. Start the Flask REST API

With the virtual environment activated, run:

```bash
python run.py
```

The development server runs at:

```text
http://127.0.0.1:5000
```

Open the root URL:

```text
http://127.0.0.1:5000/
```

The root URL returns JSON (not an HTML dashboard):

```json
{
  "status": "running",
  "application": "MFG-CP-05 Condition Monitoring API",
  "message": "Development server is running. Use the REST API endpoints.",
  "api_base": "/api"
}
```

Stop the development server with `Ctrl+C`.

### 2. Run the Sprint 1 CLI

Open another terminal in the project root, activate `.venv`, and run:

```bash
python main.py
```

The CLI menu provides options to:
- List assets.
- Read asset indicator readings for a date/time range.
- Run condition-monitoring rules.
- List alerts.
- Confirm an alert and create a work order.
- Mark an alert as a false alarm.
- View sensor and asset health.
- View the detection summary.
- Export an alert report to CSV.

## Database

The application maps seven tables through SQLAlchemy models.

| Table | Description |
|---|---|
| `asset` | Equipment and asset details |
| `sensor` | Sensor information associated with assets |
| `sensor_reading` | Stored sensor readings and timestamps |
| `threshold` | Threshold limits by indicator and asset class |
| `failure_record` | Recorded equipment failure details |
| `alert` | Generated threshold and trend alerts |
| `work_order` | Maintenance work orders created from confirmed alerts |

The first five tables and their sample data come from `sql/dataset.sql`. The `alert` and `work_order` tables are created by the migration in `migrations/versions/0001_create_alert_work_order.py`.

## API Endpoints

Base URL:

```text
http://127.0.0.1:5000
```

### Main condition-monitoring API

| Method | Endpoint | Input / purpose | Success response |
|---|---|---|---|
| POST | `/api/rules/run` | JSON body with `from` and `to`; executes condition rules | `200` with alert and reading counts |
| GET | `/api/assets` | Returns asset health information | `200` |
| GET | `/api/assets/{asset_id}/readings` | Query parameters: `indicator`, optional `from` and `to` | `200` with valid readings and invalid count |
| GET | `/api/alerts` | Optional `status` and `asset_id` query parameters | `200` |
| POST | `/api/alerts/{alert_id}/confirm` | Confirms an open alert and creates a work order | `201` |
| POST | `/api/alerts/{alert_id}/false-alarm` | JSON body with a `reason` | `200` |
| GET | `/api/health/sensors` | Returns sensor health | `200` |
| GET | `/api/report/detection` | Returns failure-detection summary | `200` |

### Additional asset CRUD endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/assets` | Create an asset |
| GET | `/api/v1/assets/{asset_id}` | Retrieve one asset |
| PUT | `/api/v1/assets/{asset_id}` | Update an asset |
| DELETE | `/api/v1/assets/{asset_id}` | Delete an asset when it has no dependent sensors or alerts |
| GET | `/api/v1/assets/{asset_id}/health` | Retrieve health for one asset |

### Example: Run condition-monitoring rules

Request:

```http
POST /api/rules/run
Content-Type: application/json
```

JSON body:

```json
{
  "from": "2026-06-01T00:00:00",
  "to": "2026-06-30T10:00:00"
}
```

The response includes:
- `alerts_created`
- `invalid_readings`
- `readings_read`
- `alert_ids`

### Example: List open alerts

```http
GET /api/alerts?status=open
```

Supported alert statuses are `open`, `confirmed`, and `false_alarm`.

## API Error Responses

The API returns JSON error responses. For example:

```json
{
  "error": "Unknown asset_id."
}
```

The route handlers use the following status codes where applicable:

| HTTP status | Meaning |
|---|---|
| `400` | Invalid query parameter or unsupported value |
| `404` | Requested asset or alert was not found |
| `409` | Conflicting operation, such as attempting to delete an asset with dependent records |
| `422` | Invalid request body or date range |
| `500` | Unexpected server-side error |

## Business Rules Implemented

- Threshold limits are retrieved from the `threshold` table.
- A threshold alert is generated when the configured number of consecutive valid readings exceed the applicable limit. The current configuration defaults to three readings, and the implementation requires consecutive readings to be exactly 10 minutes apart.
- Trend detection compares the latest six valid readings in the requested range with the preceding 144 valid readings when at least 150 valid readings are available. The default trend factor is `1.3`.
- NULL and physically invalid readings are excluded from rule evaluation and counted.
- Only one open alert is allowed per asset and indicator by the current rule check.
- Confirming an open alert creates a work order. The criticality mapping is A → P1 / 24 hours, B → P2 / 72 hours, and C → P3 / 168 hours.
- A sensor is considered silent when it has no reading at or before the configured as-of time, or its latest reading is older than the configured silent interval (default 30 minutes).
- Failure detection checks whether an alert for the same asset was raised within the configured period before a recorded failure (default 14 days).

## Configuration

The application reads configuration from `.env`.

| Setting | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy MySQL connection URL | `mysql+pymysql://root@localhost/condition_db` |
| `AS_OF_TIME` | Reference time used by health checks | `2026-06-30 10:00:00` |
| `CONSECUTIVE_READINGS` | Number of consecutive readings for threshold detection | `3` |
| `TREND_FACTOR` | Trend comparison multiplier | `1.3` |
| `SILENT_MINUTES` | Minutes after which a sensor is considered silent | `30` |
| `DETECTION_WINDOW_DAYS` | Failure-detection lookback period | `14` |

## Testing

Run the automated test suite from the project root with the virtual environment activated:

```bash
python -m pytest -v
```

Or run:

```bash
python -m pytest -q
```

The test configuration in `tests/conftest.py` uses an isolated SQLite in-memory database for the automated tests. The test suite covers API behavior and condition-monitoring logic. Run the tests in your local environment to obtain the current result; test results are not claimed here because they have not been executed as part of preparing this README.

## Helper Batch Files

The project includes Windows batch files:

| File | Purpose |
|---|---|
| `run_server.bat` | Starts the Flask development server |
| `run_cli.bat` | Starts the Sprint 1 CLI |
| `run_tests.bat` | Runs the automated tests |

You can also run the equivalent Python commands shown above directly from Git Bash or the VS Code terminal.

## Git and Security Notes

- Commit source code, tests, SQL scripts, migrations, documentation, and `.env.example`.
- Do not commit `.env`, `.venv/`, Python cache files, or generated test/cache output.
- Keep database credentials out of source code and GitHub.
- Back up `condition_db` before running the dataset script because it drops and recreates that database.

## Troubleshooting

| Problem | Suggested check |
|---|---|
| `No module named flask` | Activate `.venv` and run `python -m pip install -r requirements.txt`. |
| `.venv/Scripts/activate: No such file or directory` | Create the environment first with `py -3.12 -m venv .venv`. |
| `Unknown database condition_db` | Execute `sql/dataset.sql` if the dataset has not been loaded. |
| `Table 'condition_db.alert' doesn't exist` | Run `flask --app run.py db upgrade`. |
| `Unknown column` in an application table | Compare the SQLAlchemy model with the database schema and check the migration status before making manual schema changes. |
| MySQL access denied | Check the username, password, host, and database name in `.env`. |
| API returns HTTP 500 | Read the Flask terminal traceback and verify the database connection and migration state. |

## Project Scope

This project is a practice condition-monitoring backend based on stored sample data. It provides rule-based alert generation, asset and sensor health information, work-order creation, and failure-detection reporting. It is not a production deployment and does not implement live sensor ingestion or machine-learning-based prediction.
