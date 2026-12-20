# Evaluation checklist and viva/demo script

This guide maps the two uploaded evaluation screenshots to tangible evidence in this repository. A strong score depends on demonstrating the project and explaining the decisions; the ZIP alone cannot guarantee a rating.

## Sprint 1 — 75 technical points + 15 communication points in the screenshot

| Screenshot criterion | Weight | Evidence in this project | What to show |
|---|---:|---|---|
| Python fundamentals & data structures | 15 | `main.py`, `app/logic.py`, `config.py` | Menu dictionary, variables, loops, conditions, functions, list/dict comprehensions, configuration values and input validation |
| OOP & advanced Python | 20 | `app/models.py`, `app/extensions.py`, `config.py` | SQLAlchemy model classes, attributes, relationships, app factory, configuration inheritance; keep explanation to basic class/object concepts covered in Sprint 1 |
| Exceptions, files, type hints & requests | 10 | `app/logic.py`, `main.py`, `app/routes.py` | Custom validation exceptions, try/except, CSV `with open`, JSON request handling, invalid rows counted/excluded |
| Version control & agile practice | 10 | `.gitignore`, README Git commands | Commit history, working branch, README stories and acceptance criteria; add your real Jira screenshots/board separately |
| Testing & project delivery | 20 | `tests/`, README | pytest output, invalid/valid manual log, README setup, runnable CLI and Flask app |
| Communication & presentation | 15 | This guide | Explain menu flow, F-01 and why invalid readings are not used |

### Sprint 1 short explanation

“The CLI is the Sprint 1 interface. It uses a menu dictionary to let the user select operations. Each operation calls a separate function, validates the input, reads the MySQL data through SQLAlchemy, and handles errors using exceptions. Invalid readings are counted and excluded from the rules. The report can be exported to CSV using a context manager, so the file is closed safely.”

## Sprint 2 — 75 technical points + 15 communication points in the screenshot

| Screenshot criterion | Weight | Evidence in this project | What to show |
|---|---:|---|---|
| Flask API design | 20 | `app/__init__.py`, `app/routes.py` | App factory, blueprints, 8 required TDD endpoints, GET/POST/PUT/DELETE, status codes and environment configuration |
| CRUD, validation & CORS | 15 | `/api/v1/assets` routes, API error handlers, `Flask-Cors` | Create/read/update/delete asset; invalid body returns 422; unknown status returns 400; missing resource 404; conflicts 409; CORS header |
| SQL DDL, DML & transactions | 15 | `sql/dataset.sql`, `docs/evaluation_sql.sql`, migration | Existing dataset schema; two trainee tables; INSERT/UPDATE/DELETE examples; commit/rollback/savepoint |
| SQL queries: joins, aggregates & subqueries | 15 | `docs/evaluation_sql.sql` | JOINs, COUNT/SUM/AVG, GROUP BY, HAVING, IN subquery, correlated subquery and CTE examples |
| SQLAlchemy ORM & migrations | 10 | `app/models.py`, `migrations/versions/0001_create_alert_work_order.py` | Seven mapped tables, FK relationships, SQLAlchemy session, Flask-Migrate upgrade |
| Communication & presentation | 15 | This guide, README, Postman collection | API README, explain R-02/R-03, run a 10-minute demo |

### Evaluator-ready API definitions

- **GET:** Retrieves existing data from the server without changing it.
- **POST:** Sends data to the server to create a resource or trigger an operation.
- **PUT:** Updates an existing resource using the values sent by the client.
- **DELETE:** Removes a resource, provided referential-integrity rules allow it.
- **Blueprint:** Groups related Flask routes into a separate module so the application remains organized.
- **Application factory:** A function that creates and configures the Flask application, registers extensions and blueprints, and supports different configurations for testing and development.
- **CORS:** A browser security mechanism; Flask-CORS adds the response headers that permit the configured frontend origin to call the API.
- **ORM:** Maps database tables to Python classes and rows to objects, allowing queries and transactions through SQLAlchemy.
- **Migration:** A version-controlled database schema change; `flask db upgrade` applies the migration to create the trainee tables.

### Rule explanations for viva

**F-01 — Readings:** The API receives an asset ID, indicator and optional time range. The query joins `sensor_reading` to `sensor`, filters by asset and indicator, sorts by reading time, validates the physical range, and returns valid values plus invalid count.

**F-02 — Threshold:** Read valid readings in ascending time order. If three values are above the threshold and each pair is exactly ten minutes apart, create one threshold alert. The first and last timestamps are stored. The alert's `raised_at` is the third reading's timestamp so replaying historical dataset events can be compared with historical failure dates.

**F-03 — Trend:** Take the latest six valid readings and the 144 valid readings immediately before them. Calculate both means. Create a trend alert only when the previous-day mean is positive and the latest-hour mean is greater than 1.3 times that mean.

**F-04/F-05 — Review and work order:** Only an open alert can be confirmed or rejected. Confirmation creates one work order: criticality A → P1/24 hours; B → P2/72 hours; C → P3/168 hours. The unique alert reference in `work_order` and status check prevent a second work order for the same alert. False alarm requires a reason.

**F-06 — Sensor health:** Find the latest reading at or before the configured as-of time. If absent or older than 30 minutes, mark silent. Asset health is silent if any sensor is silent; otherwise watch if an open alert exists; otherwise ok.

**F-07 — Detection summary:** For each failure, look for an alert on the same asset raised from 14 days before the failure through the failure time. Count matched failures and calculate alerts per asset per week.

## 10-minute demonstration order

1. Show the dashboard and explain the problem: readings existed but were not being reviewed, so deterioration could be missed.
2. Show MySQL row counts: 6 assets, 18 sensors, 3 threshold rows, 5 failures, 76,245 readings.
3. Show the seven ORM model classes and point out the five supplied tables plus trainee-created `alert` and `work_order`.
4. Run `POST /api/rules/run` for `2026-06-01 00:00:00` through `2026-06-30 23:59:59`.
5. Show A-101's threshold alert and hand-check its three consecutive readings.
6. Show A-102 trend readings and explain the 6-versus-144 mean comparison.
7. Show invalid reading count for A-203 and the NULL reading for A-201.
8. Show `GET /api/health/sensors`; point out S-A202-TMP is silent at the configured as-of time.
9. Confirm one open alert; show priority and due time. Confirming it again should return HTTP 409.
10. Show detection summary and explain the 14-day matching window; finish with `pytest -v`.

## Before evaluation

- Load the supplied SQL into the separate `condition_db_sprint12` database and verify all five row counts.
- Run Flask migration successfully and confirm all seven tables exist.
- Run the API rule scan once and save the JSON response.
- Save a hand-check worksheet for A-101 and A-102 with raw timestamps and values.
- Capture screenshots of dashboard, Postman success/validation/conflict responses, MySQL tables, migration success, pytest pass and Git history.
- Use your actual project branch and Jira user stories. Do not fabricate commits, screenshots, or test results.
