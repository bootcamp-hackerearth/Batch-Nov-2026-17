from flask import Flask, jsonify, request

app = Flask(__name__)
trainees = [{"id": 1, "name": "Alice", "email": "alice@ex.com", "score": 92}]


def error(message, code):
    return jsonify({"error": message}), code


@app.get("/")
def hello():
    return "Hello, Flask!"


@app.get("/api/v1/trainees")
def list_trainees():
    return jsonify(trainees), 200


@app.get("/api/v1/trainees/<int:trainee_id>")
def get_trainee(trainee_id):
    for t in trainees:
        if t["id"] == trainee_id:
            return jsonify(t), 200
    return error("Trainee not found", 404)


@app.post("/api/v1/trainees")
def create_trainee():
    data = request.get_json(silent=True)  # None if the body is not valid JSON
    if not isinstance(data, dict):
        return error("Body must be a JSON object", 400)

    missing = [f for f in ("name", "email", "score") if f not in data]
    if missing:
        return error(f"Missing fields: {', '.join(missing)}", 400)

    for field in ("name", "email"):
        if not isinstance(data[field], str) or not data[field].strip():
            return error(f"{field} must be a non-empty string", 422)
    if type(data["score"]) is not int or not 0 <= data["score"] <= 100:
        return error("score must be an integer from 0 to 100", 422)
    if any(t["email"] == data["email"] for t in trainees):
        return error("Email already exists", 409)

    new = {"id": len(trainees) + 1, "name": data["name"],
           "email": data["email"], "score": data["score"]}
    trainees.append(new)
    return jsonify(new), 201
