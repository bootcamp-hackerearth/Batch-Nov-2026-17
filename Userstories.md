# MFG-CP-05 - Sprint 2 User Stories

Project: condition alert tool for plant reliability. A Flask API on MySQL reads stored sensor readings, applies a threshold rule and a trend rule, creates alerts, turns confirmed alerts into work orders and shows asset health.

Roles: **Maintenance planner**, **Technician**, **Plant manager**, **Developer**

Out of scope (BRD section 4.2): model training, live sensors, simulators and external datasets. All data is read from the project database.

| Story | Feature | Endpoint(s) | Tests |
|---|---|---|---|
| US-01 Database, models and migrations | - | - | row-count test |
| US-02 Read readings | F-01 | `GET /api/assets/{id}/readings` | T-04 |
| US-03 Threshold alerts | F-02 | `POST /api/rules/run` | T-01, T-02 |
| US-04 Trend alerts | F-03 | `POST /api/rules/run` | T-05, T-06 |
| US-05 One open alert per problem | R-05 | `POST /api/rules/run` | T-03 |
| US-06 Alert review | F-04 | `GET /api/alerts`, `POST .../false-alarm` | API tests |
| US-07 Work orders | F-05 | `POST /api/alerts/{id}/confirm` | T-08, T-09 |
| US-08 Sensor and asset health | F-06 | `GET /api/health/sensors`, `GET /api/assets` | T-07 |
| US-09 Detection summary | F-07 | `GET /api/report/detection` | T-10 |
| US-10 Errors, tests and documentation | - | all 8 | all |
| US-11 Asset CRUD (extra) | - | `POST/GET/PATCH/DELETE /api/assets` | `test_crud.py` |

---

## US-01: Database, Models and Migrations

As a developer, I want the provided dataset and the two new tables in MySQL with SQLAlchemy models and migrations, so that every rule and endpoint works on one agreed schema.

### Acceptance Criteria

- The provided file `MFG-CP-05_condition_dataset.sql` is loaded into `condition_db`: 6 assets, 18 sensors, 76,245 readings, 3 thresholds and 5 failure records.
- The models for `asset`, `sensor`, `sensor_reading`, `threshold` and `failure_record` mirror the provided tables exactly (names, types, keys, the `UNIQUE (sensor_id, reading_time)` constraint, and a nullable `value`).
- The tables `alert` and `work_order` are created by the application with the columns and keys defined in the TDD. `work_order.alert_id` is unique, so one alert has at most one work order.
- `alert.status` can only be `open`, `confirmed` or `false_alarm`. `alert.alert_type` can only be `threshold` or `trend`.
- Flask-Migrate migrations create the schema on an empty database (`flask db upgrade`).
- `create_app()` builds the app. The database URL, as-of time and rule limits are read from `.env`, and `.env.example` is committed. No password is committed.
- A test confirms the row counts of the provided tables.

---

## US-02: Read Readings and Exclude Invalid Ones

As a maintenance planner, I want to see the readings of one asset and indicator for a time window, so that I can check what the machine did before an alert.

### Acceptance Criteria

- `GET /api/assets/{asset_id}/readings?indicator=&from=&to=` returns `[{reading_time, value}]` in time order.
- An unknown asset returns `404`.
- A missing or unknown indicator, or a malformed or reversed time window, returns `400`.
- Readings that are NULL or outside the physical range are excluded and counted, never used (R-07):
  - vibration below 0 or above 100 mm/s
  - temperature below -20 or above 150 degrees C
  - current below 0 or above 500 A
- The vibration reading of -1 on A-203 (18 June 12:00) and the missing temperature on A-201 (22 June 06:00) are excluded and counted as invalid (T-04).
- The application only reads `sensor_reading`. No endpoint or function writes to it (R-09).

---

## US-03: Threshold Alerts

As a maintenance planner, I want an alert when a reading stays above its limit for three readings in a row, so that I am warned about a problem without reacting to a single spike.

### Acceptance Criteria

- `POST /api/rules/run` with `{from, to}` applies the threshold rule to every asset and indicator and returns `200 {alerts_created, invalid_readings}`.
- If `from` is after `to`, the response is `422`.
- Limits come from the `threshold` table: vibration 7.1 mm/s for class II and 4.5 mm/s for class I, temperature 85 degrees C for all classes (R-01).
- An alert of type `threshold` is created when 3 valid readings in a row are strictly above the limit, 10 minutes apart with no gap (R-02, BR-02).
- The alert stores `first_reading_time`, which is the time of the first of the 3 readings.
- A reading equal to the limit is not above it. An invalid or missing reading breaks the run.
- T-01: a class II asset with 3 vibration readings of 7.2 in a row creates one threshold alert.
- T-02: readings of 7.2, 7.2 and then 7.0 create no alert.
- On the provided data, A-101 vibration of 7.4 to 7.8 from 12 June 08:00 creates a threshold alert with `first_reading_time` 12 June 08:00.
- Current has no limit in the threshold table, so it never creates an alert.

---

## US-04: Trend Alerts

As a maintenance planner, I want an alert when the last hour is clearly higher than the previous day, so that I can see a machine drifting before it reaches its limit.

### Acceptance Criteria

- The mean of the last 6 valid readings (1 hour) is compared with the mean of the 144 valid readings before them (the previous 24 hours).
- If `day_mean > 0` and `hour_mean > 1.3 * day_mean`, an alert of type `trend` is created. The factor `1.3` is configurable (`TREND_FACTOR`).
- The rule is applied at every reading in the `from`/`to` range of the run, and needs 150 valid readings.
- T-05: hour mean 14.0 and day mean 10.0 create one trend alert (14.0 is more than 13.0).
- T-06: hour mean 12.0 and day mean 10.0 create no trend alert (12.0 is less than 13.0).
- On the provided data, A-102 vibration of about 4.6 from 27 June 14:00 to 14:50 creates a trend alert, although 4.6 is below the class II limit of 7.1.
- Invalid readings are excluded from both means.

---

## US-05: One Open Alert per Problem

As a maintenance planner, I want only one open alert for each asset and indicator, so that my list shows each problem once.

### Acceptance Criteria

- While an alert is open for an asset and indicator, no new alert is created for that asset and indicator, from either rule (R-05, BR-02).
- T-03: running the rules twice on data that breaks the limit leaves exactly one open alert for the asset and indicator.
- An open threshold alert blocks a trend alert for the same asset and indicator, and the other way round.
- When an alert is confirmed or marked as a false alarm, a later run may create a new alert for the same asset and indicator.
- A second run over the same data creates no duplicates (`alerts_created` is 0).

---

## US-06: Alert Review

As a maintenance planner, I want to list open alerts and either confirm them or reject them with a reason, so that only real problems become maintenance work.

### Acceptance Criteria

- `GET /api/alerts?status=open` lists alerts with `alert_id`, `asset_id`, `indicator`, `alert_type`, `first_reading_time`, `raised_at`, `status` and `work_order_id`. Without `status`, all alerts are listed.
- An unknown status value returns `400`.
- `POST /api/alerts/{alert_id}/false-alarm` with `{reason}` sets the status to `false_alarm`, stores the reason and returns `200 {status: "false_alarm"}`.
- An empty or missing reason returns `422`. An alert that is not open returns `409`. An unknown alert returns `404`.
- The status moves only `open -> confirmed` or `open -> false_alarm`. Both end states are final.

---

## US-07: Work Orders

As a technician, I want each confirmed alert to create one work order with a priority and due time, so that I know what to fix and by when.

### Acceptance Criteria

- `POST /api/alerts/{alert_id}/confirm` creates one work order and returns `201 {work_order_id, priority, due_by}`.
- Priority follows the asset criticality: A gives P1, B gives P2, C gives P3 (R-06).
- `due_by` is the creation time plus 24 hours for A, 72 hours for B and 168 hours for C.
- The alert status becomes `confirmed` and the alert stores its `work_order_id`.
- T-08: confirming an alert on a criticality A asset at 10:00 gives `due_by` of the next day at 10:00, priority P1.
- T-09: confirming the same alert twice returns `409` the second time, and exactly one work order exists.
- An unknown alert returns `404`.

---

## US-08: Sensor and Asset Health

As a plant manager, I want to see which sensors have gone silent and the health of every asset, so that missing data is never mistaken for a healthy machine.

### Acceptance Criteria

- For each sensor, the latest valid reading at or before the as-of time (`AS_OF_TIME` in `.env`, default `2026-06-30 10:00:00`) is found.
- A sensor is `silent` when that reading is more than 30 minutes before the as-of time, or no reading exists (R-04, BR-04). Otherwise it is `ok`.
- `GET /api/health/sensors` returns `[{sensor_id, last_reading_time, status}]`.
- T-07: with an as-of time of 10:00 and a latest reading at 09:25, the sensor is silent (35 minutes is more than 30).
- On the provided data, `S-A202-TMP` (last reading 30 June 09:20) is silent at the as-of time.
- `GET /api/assets` returns `[{asset_id, health}]`. An asset is `silent` if any of its sensors is silent, `watch` if it has an open alert, and `ok` otherwise. Silent takes priority over watch.

---

## US-09: Detection Summary

As a plant manager, I want to know how many recorded failures had an alert shortly before them, so that I can judge whether the tool would have helped.

### Acceptance Criteria

- `GET /api/report/detection` returns `200 {failures, detected, alerts_per_asset_per_week}`.
- A failure counts as detected when an alert for the same asset was raised in the 14 days before the failure time (R-08, `DETECTION_WINDOW_DAYS`).
- `failures` is the total number of failure records. `detected` is the number with such an alert.
- `alerts_per_asset_per_week` is the total number of alerts divided by (number of assets multiplied by the number of weeks in the data period).
- T-10: a failure on 20 June with an alert on 10 June, and a second failure with no alert, give `detected` 1 of `failures` 2.
- The counts for the 5 provided failures match a hand count.

---

## US-10: Errors, Tests and Documentation

As a developer, I want every endpoint to give clear errors and every requirement to be tested and documented, so that the project can be checked and handed over.

### Acceptance Criteria

- All 8 endpoints return JSON errors with the codes in TDD section 14: `400` invalid input, `404` unknown id, `409` wrong state, `422` empty reason or reversed range.
- Acceptance tests T-01 to T-10 are automated in pytest and pass from a clean setup.
- Each endpoint has tests for success and for each of its error codes.
- A Postman collection covers all 8 endpoints with success and error cases and is exported to the repository.
- The README explains setup (MySQL, `.env`, loading the data, migrations), how to run the app, how to run the tests, and lists the endpoints with their error codes.
- The traceability matrix (BR-01 to BR-04 and the tests that cover them) is completed.
- One asset (A-101) is checked by hand against the raw readings, and the result is written down next to the system output.
- No secrets are committed. `.env` is ignored and `.env.example` is committed.

---

## US-11: Asset CRUD (Extra)

As a maintenance planner, I want to add, view, change and remove my own test assets, so that I can try the system without touching the provided plant data.

### Acceptance Criteria

- The code is in `app/crud.py`.
- `POST /api/assets` with `asset_id`, `name`, `asset_class` (I or II), `criticality` (A, B or C) and an optional `zone` creates an asset and returns `201`.
- A duplicate `asset_id` returns `409`. A missing or invalid field returns `400`.
- `GET /api/assets/{asset_id}` returns the asset with a `protected` flag. An unknown asset returns `404`.
- `PATCH /api/assets/{asset_id}` changes only the fields that are sent and returns `200`. `asset_id` cannot be changed. An invalid value returns `400`.
- `DELETE /api/assets/{asset_id}` deletes the asset and returns `204`.
- An asset that has sensors, failure records, alerts or work orders is protected: changing or deleting it returns `409` and nothing changes. All provided assets are protected.
- Creating, changing and deleting a new asset leaves every other table unchanged.
- A new asset without sensors shows as `silent` in `GET /api/assets`, never as healthy (BR-04).
- Tests cover every success and error case, and a Postman folder runs the full cycle and cleans up after itself.

---

## Assumptions and Decisions to Record

The documents leave these open. They are recorded here and in the README.

1. `raised_at` of an alert is the time of the reading that completed the pattern (the third reading for a threshold alert, the last of the 6 readings for a trend alert). Rules run on historical data, so using the clock time would break the detection summary.
2. An invalid or missing reading breaks a threshold run, because the BRD requires no gap in time.
3. The trend rule is applied at every reading in the requested range, and the one-open-alert rule keeps it from repeating.
4. Sensor health uses the latest valid reading at or before the as-of time.
5. Weeks in the data period are calculated as days divided by 7.
6. Malformed input returns `400`. `422` is used only for a reversed `from`/`to` in `POST /api/rules/run` and for an empty false-alarm reason, as in the TDD.
7. Assets with attached data are protected from change and deletion (CRUD extra). Asset ids are stored in capitals.
