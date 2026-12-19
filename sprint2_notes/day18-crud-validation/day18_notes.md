# Day 18 Notes – CRUD APIs, Validation & CORS
W4D3 | 09-12-2026 | Pod plan MC-18 | Branch: `day18-crud-validation / feature/crud-validation`

## What it is
CRUD means Create, Read, Update, Delete, mapped to POST, GET, PUT/PATCH and DELETE. Validation checks incoming data before it is used. CORS is the browser rule that lets a page from one origin call an API on another origin, enabled on the server with response headers.

## Why it is used
The MFG-CP-05 API must reject bad data (unknown sensor, invalid readings, future failure time) with clear JSON errors, and the dashboard front end will call it from a different origin.

## Key terms
- CRUD
- Validation and JSON error handlers
- Status codes 400/404/409/422
- CORS and `flask-cors`
- Idempotency (safe to repeat)

## Explain it in 5 points
1. Each CRUD action has a method and a status code.
2. Validate every field and return a clear JSON error.
3. Use one error format across the whole API.
4. CORS is enforced by browsers, not by Postman.
5. Test both success and failure cases.

## Where it is used in MFG-CP-05
`POST /api/v1/failures` returns 422 when the failure time is in the future.

## Today's project task (MFG-CP-05)
Create MySQL tables `alert` and `failure_event` with their SQLAlchemy models.

## Doubts to clear with pod or trainer
- When should an error be 409 rather than 422?
- Which origins should be allowed in CORS for the dashboard?

## My own notes
(Write in your own words after the discussion.)
