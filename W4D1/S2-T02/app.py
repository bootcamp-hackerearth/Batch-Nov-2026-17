from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary in-memory storage for this guided exercise.
students = [
    {"id": 1, "name": "Arun", "age": 22},
    {"id": 2, "name": "Kumar", "age": 23},
]


@app.get("/")
def home():
    return "Welcome to Flask!"


@app.get("/hello")
def hello():
    return "Hello World! Flask is working."


@app.get("/api/students")
def get_students():
    return jsonify({
        "message": "Students retrieved successfully",
        "students": students,
    }), 200


@app.post("/api/students")
def create_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    name = data.get("name")
    age = data.get("age")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Valid name is required"}), 400

    if type(age) is not int or age <= 0:
        return jsonify({"error": "Age must be a positive integer"}), 400

    new_id = max((student["id"] for student in students), default=0) + 1
    new_student = {"id": new_id, "name": name.strip(), "age": age}
    students.append(new_student)

    return jsonify({
        "message": "Student created successfully",
        "student": new_student,
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
