from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from flask import Flask, request, jsonify

app = Flask(__name__)
CORS(app, origins=["http://localhost:5001"])

students = [
    {"id": 1, "name": "A", "age": 22},
    {"id": 2, "name": "B", "age": 21}
]

next_id = 3


def find_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return student
    return None

def validate_student(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    if "name" not in data:
        return "Name is required"

    if not isinstance(data["name"], str):
        return "Name must be a string"

    if not data["name"].strip():
        return "Name cannot be empty"

    if "age" not in data:
        return "Age is required"

    if type(data["age"]) is not int:
        return "Age must be an integer"

    if data["age"] <= 0:
        return "Age must be greater than zero"

    return None

# READ - All students
@app.get("/students")
def get_students():
    return jsonify(students), 200


# READ - Individual student
@app.get("/students/<int:student_id>")
def get_student(student_id):
    student = find_student(student_id)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student), 200


# CREATE
@app.post("/students")
def create_student():
    global next_id

    data = request.get_json()

    error = validate_student(data)

    if error:
        return jsonify({"error": error}), 400

    student = {
        "id": next_id,
        "name": data["name"].strip(),
        "age": data["age"]
    }

    students.append(student)
    next_id += 1

    return jsonify(student), 201

# UPDATE
@app.put("/students/<int:student_id>")
def update_student(student_id):
    student = find_student(student_id)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    data = request.get_json()

    error = validate_student(data)

    if error:
        return jsonify({"error": error}), 400

    student["name"] = data["name"].strip()
    student["age"] = data["age"]

    return jsonify(student), 200


# DELETE
@app.delete("/students/<int:student_id>")
def delete_student(student_id):
    student = find_student(student_id)

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    students.remove(student)

    return "", 204

@app.errorhandler(HTTPException)
def handle_http_error(error):
    response = error.get_response()

    response.data = app.json.dumps({
        "error": error.name,
        "message": error.description
    })

    response.content_type = "application/json"

    return response