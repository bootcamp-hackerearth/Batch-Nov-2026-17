# API-only Temperature and Current alert test

This test uses Postman only. It does not change or run the CLI.

## Endpoints added

- `GET /api/v1/sensors` — list registered sensor IDs; supports `asset_id` and `indicator` filters.
- `GET /api/v1/thresholds` — list threshold configuration.
- `PUT /api/v1/thresholds/<indicator>/<asset_class>` — create/update a threshold.
- Existing reading CRUD remains under `/api/v1/readings`.

Both `/api/...` and `/api/v1/...` prefixes are supported by the Flask app.

## Test sequence

1. `GET /api/v1/sensors` and confirm `S-A101-TMP` and `S-A101-CUR` exist.
2. `GET /api/v1/thresholds` and confirm temperature `all` is 85.000.
3. `PUT /api/v1/thresholds/current/all` with `{"limit_value": 100}`. **100 A is only a demo threshold** so the current alert path can be exercised; use the approved BRD/engineering value for a real deployment.
4. Create these temperature readings with `POST /api/v1/readings`:
   - `S-A101-TMP`, `2026-07-01T00:00:00`, `90`
   - `S-A101-TMP`, `2026-07-01T00:10:00`, `95`
   - `S-A101-TMP`, `2026-07-01T00:20:00`, `98`
5. Create these current readings with `POST /api/v1/readings`:
   - `S-A101-CUR`, `2026-07-01T00:00:00`, `120`
   - `S-A101-CUR`, `2026-07-01T00:10:00`, `125`
   - `S-A101-CUR`, `2026-07-01T00:20:00`, `130`
6. Run `POST /api/v1/rules/run` with `{"from":"2026-07-01T00:00:00","to":"2026-07-01T00:20:00"}`.
7. Check `GET /api/v1/alerts?status=open&asset_id=A-101`.

The rule requires three valid readings above the threshold, exactly 10 minutes apart. The values above are within the physical validation ranges (temperature -20..150; current 0..500) and above the configured alert thresholds.

## Important checks

- A reading is saved by the API only when POST returns `201 Created`. Then verify it with `GET /api/v1/readings?sensor_id=S-A101-TMP` or the matching current sensor.
- `.env` points the API to `condition_db`. In MySQL Workbench run `SELECT DATABASE();` and ensure you are inspecting `condition_db` before querying `sensor_reading`.
- `sensor_id + reading_time` must be unique. If the sample is run again, use a new date/time; otherwise the API returns `409`.
- If an open alert already exists for the same asset and indicator, `run_rules` will not create a duplicate. Review open alerts first.
- Current threshold 100 A is a test-only example, not a value stated in the supplied dataset. Replace it with the approved threshold when the BRD specifies one.
