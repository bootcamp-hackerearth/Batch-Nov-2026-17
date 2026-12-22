# S2-T06 – Reading and Window Feature Tables

This package is a starter implementation for the MFG-CP-05 project task:
- Create MySQL `reading` with its composite key and sensor relationship.
- Create MySQL `window_feature` with its time-window key and asset relationship.
- Add matching SQLAlchemy models.

## Important: check the existing project before applying
Your project already contains `asset` and `sensor` work from earlier tasks. Do not drop, replace, or recreate those tables.

The TDD defines:
- `reading`: `sensor_id`, `ts`, `value`, `valid`; primary key `(sensor_id, ts)`.
- `window_feature`: `asset_id`, `window_end`, `vibration_rms`, `vibration_peak`, `vibration_kurtosis`, `temperature_mean`, `temperature_slope`, `current_mean`, `anomaly_score`.

The TDD does not explicitly state the `window_feature` primary key or its foreign key constraints. This starter uses `(asset_id, window_end)` as a practical composite primary key and `asset_id` as a foreign key to `asset`. Confirm this fits the existing project conventions before applying.

## Step 1 – Make a backup
In MySQL Workbench, export your current project database before making schema changes. Do not use `DROP TABLE`.

## Step 2 – Check parent column types
Run:
```sql
USE condition_monitoring;
SHOW CREATE TABLE asset;
SHOW CREATE TABLE sensor;
```
Replace `condition_monitoring` with your actual project database name. Check the exact type and length of `asset.asset_id` and `sensor.sensor_id`.

The SQL file below uses `VARCHAR(64)` for the identifiers so they can be indexed and used in MySQL foreign keys. If your existing parent IDs use a different type/length, change the child columns to match exactly before execution.

## Step 3 – Run the SQL
Open `sql/s2_t06_reading_window_feature.sql` in MySQL Workbench.
- Select your existing project database.
- Review the parent key types first.
- Execute the script.
- It uses `CREATE TABLE IF NOT EXISTS` and does not delete existing data.

For a MySQL time-series timestamp, this script uses `DATETIME(6)` as the practical equivalent for storing timestamp values. The TDD uses `TIMESTAMPTZ`; MySQL does not have that exact data type.

## Step 4 – Add SQLAlchemy models
Open `models/reading_window_feature_models_reference.py`.

The classes are a reference implementation using `db` from `extensions.py`. Compare the imports, naming, table names, and base class with your existing `api_models.py` before copying the two classes into the existing model module. Do not replace the existing `Asset` or `Sensor` classes.

If your project has an `api_models.py` with `from extensions import db`, retain that import style. If it uses a package-relative import, follow the existing convention.

## Step 5 – Verify in MySQL Workbench
Run:
```sql
SHOW TABLES;
DESCRIBE reading;
DESCRIBE window_feature;
SHOW CREATE TABLE reading;
SHOW CREATE TABLE window_feature;
```
Confirm:
- `reading` has a composite primary key on `sensor_id` and `ts`.
- `reading.sensor_id` references `sensor.sensor_id`.
- `window_feature` has a composite primary key on `asset_id` and `window_end`.
- `window_feature.asset_id` references `asset.asset_id`.
