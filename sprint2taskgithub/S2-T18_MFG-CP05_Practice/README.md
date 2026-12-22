# S2-T18 – Alert Confirmation and False Alarm (Practice)

This is a standalone learning/practice implementation for the two S2-T18 endpoints. It uses a local SQLite file named `practice.db`; it does not connect to or modify the main `condition_monitoring` database.

## TDD Section 14 contract

- `POST /api/v1/alerts/{alert_id}/confirm`: request may contain `work_order_id` and `technician_note`; success `201` with `work_order_id` and `due_by`; `409` when alert status is not `new`.
- `POST /api/v1/alerts/{alert_id}/false-alarm`: request contains `reason`; success `200` with `{ "status": "false_alarm" }`; `409` when alert status is not `new`.

The TDD excerpt specifies the API contract and conflict response, but does not fully define work-order table fields, due-date calculation, or the exact error JSON. This sample uses illustrative defaults for those details. Adapt the code to the actual models, services, and blueprints in your team's MFG-CP-05 repository before merging.

## Run on Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed_demo.py
python app.py
```

Server: `http://127.0.0.1:5000`

Demo alerts: `ALT-0001` and `ALT-0002` start as `new`; `ALT-0003` starts as `confirmed`.

## Postman

Import `postman/S2-T18.postman_collection.json` and run requests in order. The confirm and false-alarm requests change alert status, so run `python seed_demo.py` only after deleting the local `practice.db` if you need a fresh demo database. Do not delete or alter your main project database.

## Tests

```bash
pytest -v
```

## Suggested evidence

1. Confirm alert returns `201` with `work_order_id` and `due_by`.
2. Confirm same alert again returns `409`.
3. False-alarm request returns `200` with `false_alarm` status.
4. False-alarm same alert again returns `409`.
5. Unknown alert returns `404`.
6. GET alerts shows final statuses.

This is a practice starter, not a verified drop-in patch for your existing project repository.
