# Day 16 (W4D1) – Flask Basics & HTTP Essentials
Task: S2-T02 | Date: 07-12-2026 | Branch: `day16-flask-basics` / `feature/first-endpoints`

## Plan
1. (20 min) Install Flask, run a hello route
2. (30 min) GET and POST endpoints that accept JSON
3. (30 min) Correct status codes for valid and invalid input
4. (40 min) Test in Postman, save a collection

## Steps
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install flask
flask --app app run --debug     # default port 5000
```
```python
from flask import Flask, request, jsonify
app = Flask(__name__)
students = []

@app.get("/")
def hello():
    return "Hello, Flask!"

@app.get("/students")
def list_students():
    return jsonify(students), 200

@app.post("/students")
def add_student():
    data = request.get_json(silent=True)
    if not data or not data.get("name"):
        return jsonify(error="name is required"), 400
    student = {"id": len(students) + 1, "name": data["name"]}
    students.append(student)
    return jsonify(student), 201
```

## Key points
- GET reads, POST creates. Use `request.get_json()` to read the body.
- Status codes: 200 OK, 201 Created, 400 Bad Request, 404 Not Found.
- `silent=True` avoids a crash when the body is not valid JSON.

## Verify
- Browser shows "Hello, Flask!" at `/`.
- Postman: valid POST returns 201; empty body or missing name returns 400.
- Postman collection saved and exported to the repo.

## Common mistakes
- Forgetting the `Content-Type: application/json` header in Postman.
- Returning a dict without a status code for errors.
