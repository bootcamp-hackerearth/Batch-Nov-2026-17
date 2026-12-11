from flask import Blueprint, request

students_bp = Blueprint("students", __name__)
students = [{"id": 1, "name": "Alice", "score": 92}]


@students_bp.route("", methods=["GET"])
def list_students():
    return {"data": students}, 200


@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    for s in students:
        if s["id"] == student_id:
            return s, 200
    return {"error": "Student not found"}, 404


@students_bp.route("", methods=["POST"])
def create_student():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "name" not in data or "score" not in data:
        return {"error": "JSON with name and score is required"}, 400
    name, score = data["name"], data["score"]
    if not isinstance(name, str) or not name.strip():
        return {"error": "name must be a non-empty string"}, 422
    if type(score) is not int or not 0 <= score <= 100:
        return {"error": "score must be an integer from 0 to 100"}, 422
    new = {"id": len(students) + 1, "name": name, "score": score}
    students.append(new)
    return new, 201
