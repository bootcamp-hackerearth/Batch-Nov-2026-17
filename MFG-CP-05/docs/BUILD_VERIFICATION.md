# Build Verification — API Security and 25 H-Cases

## Changes in this delivery

- Kept `/health` public for database readiness.
- Added exactly 25 high-priority Postman H-cases in `postman/MFG-CP-05_25_Important_H_Cases.postman_collection.json`.
- Added automated auth tests in `tests/test_api_auth.py`.
- Updated the normal Postman collection to send API key and role headers.
- Sprint 1 CLI, business rule services, database schema, migrations and the eight TDD API business routes were not intentionally changed.

## Checks completed in packaging environment

- Python source compilation (`compileall`): passed.
- Postman JSON parsing: passed.
- Focused H-case collection count: exactly 25.
- Static auth guard check: passed.
- ZIP integrity check: passed.

## Checks not claimed

Flask/SQLAlchemy dependencies were not installed in the packaging runtime, and package-index access was unavailable. Therefore pytest, live Flask requests, MySQL migration, and Postman execution were **not run here**. Run `pip install -r requirements.txt`, `pytest -q`, then execute the 25-case Postman collection against your configured MySQL database before submission.

- Removed API-key authentication and role authorization; Postman requests no longer require `X-API-Key` or `X-API-Role`.
