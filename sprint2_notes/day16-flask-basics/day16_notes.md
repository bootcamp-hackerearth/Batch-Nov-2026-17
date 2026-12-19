# Day 16 Notes – Flask Basics & HTTP Essentials
W4D1 | 07-12-2026 | Pod plan MC-16 | Branch: `day16-flask-basics / feature/first-endpoints`

## What it is
Flask is a lightweight Python web framework. A route maps a URL and HTTP method to a Python function that returns a response. HTTP is the request/response protocol the API speaks: methods (GET, POST, PUT, DELETE), headers, JSON body and status codes.

## Why it is used
Every feature of MFG-CP-05 (sending sensor readings, viewing asset health, confirming alerts) is exposed as an HTTP endpoint, so the whole API rests on these basics.

## Key terms
- Route / decorator (`@app.get`, `@app.post`)
- Request, response, `jsonify`
- HTTP methods and status codes (200, 201, 400, 404, 422)
- JSON body, `Content-Type` header
- Postman collection

## Explain it in 5 points
1. Flask maps URL + method to a function.
2. GET reads data, POST creates data.
3. Request bodies are JSON; read them with `request.get_json()`.
4. Status codes tell the client what happened.
5. Postman is used to test endpoints and keep a reusable collection.

## Where it is used in MFG-CP-05
`POST /api/v1/readings` receives a JSON batch of sensor readings and returns 201 on success or 422 when the sensor is unknown.

## Today's project task (MFG-CP-05)
Create MySQL tables `asset` and `sensor` (keys and constraints from the data section) with their SQLAlchemy models.

## Doubts to clear with pod or trainer
- Difference between 400 and 422 for bad input?
- Why `silent=True` in `get_json`?
- How is the Flask dev server different from production?

## My own notes
(Write in your own words after the discussion.)
