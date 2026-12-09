from flask import Blueprint, jsonify, request, current_app

students_bp = Blueprint("students", __name__)


@students_bp.route("", methods=["GET"])
def get_students():

    students = current_app.extensions["students"]

    return jsonify(students), 200


@students_bp.route("", methods=["POST"])
def add_student():

    students = current_app.extensions["students"]

    # Validate content type
    if not request.is_json:
        return jsonify({
            "error": "Content-Type must be application/json"
        }), 415

    # Validate JSON body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    student_id = data.get("id")
    name = data.get("name")

    # Validate student ID
    if type(student_id) is not int or student_id <= 0:
        return jsonify({
            "error": "ID must be a positive integer"
        }), 400

    # Validate student name
    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Name is required"
        }), 400

    # Prevent duplicate IDs
    for student in students:
        if student["id"] == student_id:
            return jsonify({
                "error": "Student ID already exists"
            }), 409

    # Store validated student
    new_student = {
        "id": student_id,
        "name": name.strip()
    }

    students.append(new_student)

    return jsonify({
        "message": "Student created successfully",
        "student": new_student
    }), 201
