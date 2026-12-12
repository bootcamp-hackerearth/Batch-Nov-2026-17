from flask import jsonify, request, abort
from . import students_bp

# In-memory data: it resets whenever the server restarts.
students = [
    {"id": 1, "name": "Arun", "email": "arun@example.com", "age": 21},
    {"id": 2, "name": "Priya", "email": "priya@example.com", "age": 22},
]


def validate_student(data, creating=False):
    if not isinstance(data, dict):
        return "Request body must be a JSON object."

    required = ["name", "email", "age"]
    for field in required:
        if field not in data:
            return f"'{field}' is required."

    if not isinstance(data["name"], str) or not data["name"].strip():
        return "'name' must be a non-empty string."

    if not isinstance(data["email"], str) or "@" not in data["email"]:
        return "'email' must be a valid email address."

    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(data["age"], bool) or not isinstance(data["age"], int):
        return "'age' must be an integer."

    if not 1 <= data["age"] <= 120:
        return "'age' must be between 1 and 120."

    return None


@students_bp.get("")
def get_students():
    return jsonify({"success": True, "data": students}), 200


@students_bp.get("/<int:student_id>")
def get_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)
    if student is None:
        abort(404, description=f"Student with id {student_id} was not found.")
    return jsonify({"success": True, "data": student}), 200


@students_bp.post("")
def create_student():
    if not request.is_json:
        return jsonify({"success": False, "message": "Content-Type must be application/json."}), 400

    data = request.get_json(silent=True)
    error = validate_student(data, creating=True)
    if error:
        return jsonify({"success": False, "message": error}), 400

    if any(s["email"].lower() == data["email"].lower() for s in students):
        return jsonify({"success": False, "message": "A student with this email already exists."}), 409

    new_id = max((s["id"] for s in students), default=0) + 1
    student = {
        "id": new_id,
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"],
    }
    students.append(student)
    return jsonify({"success": True, "message": "Student created successfully.", "data": student}), 201


@students_bp.put("/<int:student_id>")
def update_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)
    if student is None:
        abort(404, description=f"Student with id {student_id} was not found.")

    if not request.is_json:
        return jsonify({"success": False, "message": "Content-Type must be application/json."}), 400

    data = request.get_json(silent=True)
    error = validate_student(data)
    if error:
        return jsonify({"success": False, "message": error}), 400

    if any(s["id"] != student_id and s["email"].lower() == data["email"].lower() for s in students):
        return jsonify({"success": False, "message": "A student with this email already exists."}), 409

    student.update({
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"],
    })
    return jsonify({"success": True, "message": "Student updated successfully.", "data": student}), 200


@students_bp.delete("/<int:student_id>")
def delete_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)
    if student is None:
        abort(404, description=f"Student with id {student_id} was not found.")

    students.remove(student)
    return jsonify({"success": True, "message": f"Student {student_id} deleted successfully."}), 200
