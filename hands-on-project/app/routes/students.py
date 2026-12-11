from flask import Blueprint, request

from app.responses import failure, success

students_bp = Blueprint("students", __name__)
students = [{"id": 1, "name": "Alice", "score": 92}]
next_id = 2


def find_student(student_id):
    return next((s for s in students if s["id"] == student_id), None)


def validate(data, partial=False):
    """Return (message, code) if invalid, otherwise None."""
    if not isinstance(data, dict):
        return "Body must be a JSON object", 400
    if partial and not ({"name", "score"} & data.keys()):
        return "Send name and/or score", 400
    if not partial and not {"name", "score"} <= data.keys():
        return "name and score are required", 400
    if "name" in data and (not isinstance(data["name"], str) or not data["name"].strip()):
        return "name must be a non-empty string", 422
    if "score" in data and (type(data["score"]) is not int or not 0 <= data["score"] <= 100):
        return "score must be an integer from 0 to 100", 422
    return None


@students_bp.route("", methods=["GET"])
def list_students():
    return success(students)


@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = find_student(student_id)
    if student is None:
        return failure("Student not found", 404)
    return success(student)


@students_bp.route("", methods=["POST"])
def create_student():
    global next_id
    data = request.get_json(silent=True)
    error = validate(data)
    if error:
        return failure(*error)
    student = {"id": next_id, "name": data["name"].strip(), "score": data["score"]}
    students.append(student)
    next_id += 1
    return success(student, "created", 201)


@students_bp.route("/<int:student_id>", methods=["PUT", "PATCH"])
def update_student(student_id):
    student = find_student(student_id)
    if student is None:
        return failure("Student not found", 404)
    data = request.get_json(silent=True)
    error = validate(data, partial=request.method == "PATCH")  # PUT needs all fields
    if error:
        return failure(*error)
    if "name" in data:
        student["name"] = data["name"].strip()
    if "score" in data:
        student["score"] = data["score"]
    return success(student, "updated")


@students_bp.route("/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = find_student(student_id)
    if student is None:
        return failure("Student not found", 404)
    students.remove(student)
    return "", 204
