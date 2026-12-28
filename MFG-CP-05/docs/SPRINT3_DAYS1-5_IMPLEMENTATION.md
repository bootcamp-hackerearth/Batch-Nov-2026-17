# Sprint 3 — MFG-CP-05 Project Tasks (Days 1–5)

This delivery implements the five MFG-CP-05 Project Task stories in the Sprint 3 backlog.

| Day | Story | Implementation |
|---|---|---|
| W6D1 | S3-T03 | Shared Bootstrap 5 page shell with header, navigation, main content and footer. Five pages use the same base template. |
| W6D2 | S3-T06 | Asset register table loads live assets, latest indicator values and health from `GET /api/assets`. |
| W6D3 | S3-T09 | Alert review table loads `GET /api/alerts?status=...`; status selector reloads the data. |
| W6D4 | S3-T12 | Confirm action calls `POST /api/alerts/{alert_id}/confirm` and updates the row in place with work-order ID, priority and due time. |
| W6D5 | S3-T15 | Shared CSS variables define typography and palette; responsive layouts and light/dark themes are included. |

## Pages

- `/` — overview
- `/assets` — live asset register
- `/alerts` — alert list, status filter, confirm and false-alarm actions
- `/work-orders` — maintenance work orders
- `/health` — sensor health

## Run

Use the existing setup in the root README, then start the Flask API:

```powershell
python run_api.py
```

Open `http://127.0.0.1:5000/`. The browser pages use the existing API and MySQL database; no second backend or replacement rule engine is introduced.

## Manual verification

1. Confirm `/`, `/assets`, `/alerts`, `/work-orders` and `/health` render.
2. Check the asset table is populated from `/api/assets`.
3. Change the alert status filter and verify the request changes.
4. Confirm an open alert; verify the row changes without a page reload and displays the returned work-order ID and due time.
5. Enter a false-alarm reason and verify the row changes to false alarm. An empty reason is blocked in the browser.
6. Check the pages at 375px, 768px and 1280px widths; the page layout should not create horizontal scrolling. The data tables intentionally use a responsive horizontal table viewport for wide tabular content.
7. Run `pytest -q` and verify against the configured local MySQL database before submission.

The app requires the existing database and migrations. Live database behaviour, visual browser checks, Git branch pushes and screenshots must be verified in the trainee's environment; they are not claimed as completed by this package.
