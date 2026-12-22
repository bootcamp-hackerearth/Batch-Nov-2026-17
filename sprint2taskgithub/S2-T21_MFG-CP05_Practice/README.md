# S2-T21 – MFG-CP-05 Project Practice

## APIs in this task

1. `POST /api/v1/failures` – record a labelled failure.
   - Request: `asset_id`, `failed_at`, `failure_mode`
   - Success: `201` with `failure_id`
   - TDD error: `422` when `failed_at` is in the future.

2. `POST /api/v1/models/train` – start model training and evaluation.
   - Request: `train_to`, `test_from`
   - Success: `202` with `version`
   - TDD error: `409` if training is already running.

## Important database safety
This is a standalone practice starter using SQLite at `data/practice.db`.
It does not connect to or modify your main `condition_monitoring` database.

## Run on Windows / Git Bash

```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python seed_demo.py
python app.py
```

If using Windows Command Prompt instead of Git Bash, activate with:
`venv\\Scripts\\activate`

The server runs at `http://127.0.0.1:5000`.

## Postman
Import `postman/S2-T21.postman_collection.json`.
Run requests in order:
1. Record failure – expect 201.
2. Future failure – expect 422.
3. Start model training – expect 202.
4. Start model training again – expect 409 because the first request left training marked as running.

To repeat the model training success/409 tests, stop the server, run `python seed_demo.py` again (this resets only the isolated practice database), restart `python app.py`, then run requests 3 and 4.

## Tests
In a second terminal, with the virtual environment active:
`pytest -v`

## Screenshots
Save screenshots in `screenshots/`:
1. `01_server_running.png`
2. `02_failure_created_201.png`
3. `03_future_failure_422.png`
4. `04_model_training_accepted_202.png`
5. `05_training_already_running_409.png`

## Submission
Submit source code, tests, Postman collection, README and screenshots.
Do not upload `venv/`, `__pycache__/`, `.pyc` or `data/practice.db`.
