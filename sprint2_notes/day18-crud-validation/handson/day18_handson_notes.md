# Day 18 (W4D3) – CRUD APIs, Validation & CORS
Task: S2-T08 | Date: 09-12-2026 | Branch: `day18-crud-validation` / `feature/crud-validation`

## Plan
1. (35 min) CRUD for students with an in-memory list
2. (30 min) Validate fields, add JSON error handlers
3. (25 min) Enable CORS for `http://localhost:5001`
4. (30 min) Test success and failure cases in Postman

## Endpoints
| Method | Path | Success | Failure |
|---|---|---|---|
| GET | `/api/students` | 200 | - |
| GET | `/api/students/<id>` | 200 | 404 |
| POST | `/api/students` | 201 | 400 / 422 |
| PUT | `/api/students/<id>` | 200 | 404 / 422 |
| DELETE | `/api/students/<id>` | 204 | 404 |

```python
def validate(data):
    errors = {}
    if not data or not str(data.get("name", "")).strip():
        errors["name"] = "required"
    if "age" in (data or {}) and not isinstance(data["age"], int):
        errors["age"] = "must be an integer"
    return errors

@students_bp.post("/")
def create():
    data = request.get_json(silent=True)
    errors = validate(data)
    if errors:
        return jsonify(error="validation failed", details=errors), 422
    ...
```
```python
# JSON error handlers (register in create_app)
@app.errorhandler(404)
def not_found(e):
    return jsonify(error="not found"), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify(error="internal server error"), 500
```
```bash
pip install flask-cors
```
```python
from flask_cors import CORS
CORS(app, resources={r"/api/*": {"origins": "http://localhost:5001"}})
```

## Key points
- 400 = malformed request, 422 = well-formed but invalid data. Pick one convention and stay consistent.
- Browsers block cross-origin calls unless the server sends CORS headers; Postman does not enforce CORS.
- Always return JSON errors, never HTML error pages, from an API.

## Verify
Test: create, list, get, update, delete, missing field, unknown id, bad JSON. Check the `Access-Control-Allow-Origin` response header.
