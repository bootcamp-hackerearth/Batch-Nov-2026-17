# S2-T09 – Alert and Failure Event Tables

This is a guided implementation pack for the MFG-CP-05 Predictive Maintenance project.

## What is included
- `sql/s2_t09_alert_failure_event.sql` – MySQL DDL for `alert` and `failure_event`.
- `models/alert_failure_event_models_reference.py` – SQLAlchemy model reference.
- `README.md` – safe, step-by-step integration instructions.

## Important before running SQL
1. Open your actual `condition-monitoring` project in VS Code.
2. Check the existing `asset` table:
   ```sql
   SHOW CREATE TABLE asset;
   ```
3. Confirm the exact type and length of `asset.asset_id`.
4. The example SQL below uses `asset_id VARCHAR(64)`. If your existing `asset.asset_id` differs, change the child column type to match it exactly before running the script.
5. Confirm your intended MySQL database with:
   ```sql
   SELECT DATABASE();
   ```
6. Back up the database. Do not drop or overwrite existing tables.

The TDD defines the fields and allowed values but does not specify MySQL-specific column lengths, UUID storage format, or explicit foreign-key delete behaviour. This pack uses practical MySQL choices:
- UUID values stored as `CHAR(36)`.
- `DATETIME(6)` for timestamps (MySQL equivalent choice for the TDD's `TIMESTAMPTZ`; it does not itself store a timezone).
- `VARCHAR(64)` for `asset_id` in the example, which must match the existing parent column.
- Foreign keys to `asset(asset_id)` with `ON DELETE RESTRICT` and `ON UPDATE CASCADE`.
- `CHECK` constraints for the documented allowed values (enforced by modern MySQL versions).

## Step-by-step

### Step 1 – Inspect the existing project
Open `Batch-Nov-2026-17/condition-monitoring` in VS Code. Inspect:
- `config.py` or the file containing database configuration
- `extensions.py` (to find the shared SQLAlchemy `db` object)
- the existing Asset model and its import path
- any existing model registration/import pattern

Do not create a second SQLAlchemy instance.

### Step 2 – Inspect the database
In MySQL Workbench, select the same database used by your project, then run:
```sql
SELECT DATABASE();
SHOW CREATE TABLE asset;
SHOW TABLES;
```
Make sure `alert` and `failure_event` do not already exist. If they exist, inspect them instead of running CREATE TABLE again.

### Step 3 – Run the SQL
Open `sql/s2_t09_alert_failure_event.sql`.
If needed, adjust both `asset_id` columns to exactly match the existing `asset.asset_id` type.
Run the `CREATE TABLE` statements in MySQL Workbench.
Verify:
```sql
DESCRIBE alert;
DESCRIBE failure_event;
SHOW CREATE TABLE alert;
SHOW CREATE TABLE failure_event;
```

### Step 4 – Add SQLAlchemy models
Open `models/alert_failure_event_models_reference.py`.
Copy the two model classes into the model module already used by your project, or adapt the file to your existing model package. Do not replace existing Asset/Sensor/Reading/WindowFeature classes.
Update the `Asset` relationship/import only if your project uses relationships. The reference uses string foreign-key targets and does not require importing Asset.

The reference assumes:
```python
from extensions import db
```
If your project stores `db` elsewhere, change only that import to the actual shared extension path.

### Step 5 – Register/import the models
Follow the same model import/registration pattern already used by your project so SQLAlchemy knows about both classes. Do not call `db = SQLAlchemy()` a second time.

### Step 6 – Verify integration
Use your existing project migration approach if configured. Since the SQL tables are created manually in this task, do not blindly run `db.create_all()` against a database with existing project tables.
Run the project and tests. Verify the model metadata can be imported without errors.

### Step 7 – Insert sample rows
Use an `asset_id` that already exists in your `asset` table. Example UUID values below are placeholders; replace them with unique UUIDs.

```sql
INSERT INTO alert
(alert_id, asset_id, type, indicator, raised_at, status, work_order_id, reviewed_by)
VALUES
('11111111-1111-4111-8111-111111111111', 'M-101',
 'threshold', 'vibration_rms', NOW(6), 'new', NULL, NULL);

INSERT INTO failure_event
(failure_id, asset_id, failed_at, failure_mode)
VALUES
('22222222-2222-4222-8222-222222222222', 'M-101',
 NOW(6), 'bearing');

SELECT * FROM alert;
SELECT * FROM failure_event;
```
If your asset IDs differ, replace `M-101` with a real existing value.

