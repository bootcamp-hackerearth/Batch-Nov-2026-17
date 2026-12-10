# CRUD APIs, Validation & CORS: My Notes (Day 18)

## 1. CRUD map

| Action | Method and path | Success | Errors |
|---|---|---|---|
| List | GET `/trainees` | 200 | |
| Get one | GET `/trainees/<id>` | 200 | 404 |
| Create | POST `/trainees` | 201 | 400 |
| Replace (all fields) | PUT `/trainees/<id>` | 200 | 400, 404 |
| Update (some fields) | PATCH `/trainees/<id>` | 200 | 400, 404 |
| Delete | DELETE `/trainees/<id>` | 204, no body | 404 |

## 2. Reading the request

- `request.get_json(silent=True)`: JSON body, or `None` if missing or invalid.
- `request.args`: query string. `request.headers`: headers.

**Note:** plain `get_json()` does *not* return `None` in Flask 3.x, whatever the study pack says. A non-JSON content type gives 415 and broken JSON gives 400, before my validator runs. Use `silent=True` so errors follow my envelope.

## 3. Validation

Check body, required fields, types, then ranges. Return a message, or `None` if valid.

```python
def validate_trainee(data, partial=False):
    if not isinstance(data, dict):
        return "request body must be a JSON object"
    if not partial and ("name" not in data or "score" not in data):
        return "name and score are required fields"
    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return "name must be a non-empty string"
    if "score" in data:
        score = data["score"]
        if type(score) is not int:          # also rejects True/False
            return "score must be an integer"
        if not 0 <= score <= 100:
            return f"score must be 0-100, got {score}"
    return None
```

PUT uses the full check, PATCH uses `partial=True`.

400 = bad request, 422 = valid shape but invalid value, 409 = conflicts with existing data. Be consistent.

## 4. Response envelope and serialisation

```python
from flask import jsonify

def success(data=None, message=None, code=200):
    body = {"status": "success", "data": data}
    if message:
        body["message"] = message
    return jsonify(body), code

def failure(message, code=400):
    return jsonify({"status": "error", "data": None, "message": message}), code
```

`jsonify` can't serialise my dataclass, so give it `to_dict()`. Convert `datetime` with `.isoformat()`.

## 5. PATCH pattern

```python
@trainees_bp.route("/<int:trainee_id>", methods=["PATCH"])
def update_trainee(trainee_id):
    trainee = find_trainee(trainee_id)
    if trainee is None:
        return failure("trainee not found", 404)
    data = request.get_json(silent=True)
    error = validate_trainee(data, partial=True)
    if error:
        return failure(error)
    for field in ("name", "score"):      # never let the client change id
        if field in data:
            setattr(trainee, field, data[field])
    return success(trainee.to_dict(), "updated")
```

## 6. Filtering and pagination

**Filter first, then paginate.** `total` is the filtered count.

```python
page = max(request.args.get("page", 1, type=int), 1)
per_page = max(request.args.get("per_page", 10, type=int), 1)

items = TRAINEES
if request.args.get("status") == "passing":
    items = [t for t in items if t.score >= 60]

total = len(items)
start = (page - 1) * per_page
page_items = items[start:start + per_page]
```

Return `data`, `page`, `per_page`, `total` and `status`.


