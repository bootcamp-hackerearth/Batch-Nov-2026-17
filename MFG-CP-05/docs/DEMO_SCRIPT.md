# 10-minute reviewer demonstration plan

## Sprint 1 — Python CLI (about 4 minutes)

1. Start `python run_cli.py` and explain the menu, `RULE_CONFIG` dictionary and function-based menu handling.
2. Choose option 1 and identify the six assets and their classes/criticalities.
3. Choose option 2 for A-203 / `vibration_rms` around 18 June 12:00; explain valid readings are represented as dictionaries and invalid values are excluded/countable.
4. Export CSV (option 9) and show the `with` block in `app/cli/csv_store.py`; optionally import it (option 10).
5. Explain exception handling and run `pytest -q`, including parameterized validator tests and `pytest.raises`.

## Sprint 2 — Flask, MySQL and Postman (about 6 minutes)

1. Show MySQL counts: 6 assets, 18 sensors, 3 thresholds, 5 failures and 76,245 readings; show `alert` and `work_order` created by migration.
2. Start `python run_api.py`; call `GET /health` and show database connectivity.
3. Call `POST /api/rules/run` for June 2026. Explain 3 consecutive readings and the rolling 6-versus-144 trend rule; show invalid count.
4. Call `GET /api/assets`, `GET /api/health/sensors` and `GET /api/alerts?status=open`.
5. Confirm one real open alert. Show P1/P2/P3 priority and due time; confirm again and show 409/no duplicate work order.
6. Mark another open alert as false alarm with a reason; show status and detection report.
7. Show Postman collection, migrations, SQL transaction and reporting query scripts.

## Viva points

- Thresholds are read from `threshold`, not hardcoded into rule logic.
- Invalid rows are counted but never enter threshold/trend calculations.
- A threshold sequence resets when a 10-minute timestamp gap is found.
- The rolling trend window is 6 valid readings against the previous 144 valid readings.
- An open alert is unique by asset + indicator at the service layer; work_order.alert_id is UNIQUE and confirmation is transactional.
- The project does not train models or connect to live sensors, per revised scope.
