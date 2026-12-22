# S2-T03 – Asset and Sensor Tables with SQLAlchemy Models

## Backlog deliverables
1. Create MySQL `asset` table from the TDD data section, including keys and constraints.
2. Create the SQLAlchemy `Asset` model.
3. Create MySQL `sensor` table from the TDD data section, including keys and constraints.
4. Create the SQLAlchemy `Sensor` model.

## Important: use the existing project
The supplied `shabnam.zip` project already contains:
- `api_models.py` with `Asset` and `Sensor` SQLAlchemy model classes.
- `database/schema.sql` with MySQL `asset` and `sensor` table definitions.
- `extensions.py` with the shared SQLAlchemy `db` object.

Do not overwrite the full `api_models.py` or the full `database/schema.sql`.
Use the SQL script in this package as the focused S2-T03 execution and evidence script.
Compare the model reference with your existing `api_models.py`; retain the existing models.

## Recommended location
Copy `database/s2_t03_asset_sensor.sql` into your existing project:
`condition-monitoring/database/s2_t03_asset_sensor.sql`

Keep this README or copy it into:
`condition-monitoring/docs/S2-T03_README.md`

## Run in MySQL Workbench
1. Open MySQL Workbench and connect to your local MySQL server.
2. Open `s2_t03_asset_sensor.sql`.
3. Execute the script.
4. Confirm `asset` and `sensor` appear under `condition_monitoring`.
5. Review the DESCRIBE and SELECT outputs.

The script creates:
- `asset.asset_id` as the primary key.
- `sensor.sensor_id` as the primary key.
- `sensor.asset_id` as a foreign key referencing `asset.asset_id`.
- CHECK constraints for machine class, criticality and sensor indicator.
- `ON DELETE RESTRICT` for the asset-to-sensor relationship.
