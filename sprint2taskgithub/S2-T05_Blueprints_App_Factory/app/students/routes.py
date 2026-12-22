from flask import request
from . import students_bp

# In-memory data for this guided practice only.
students = [{"id": 1, "name": "Arun", "age": 21}]

@students_bp.get("")
def get_students():
    return {"students": students}, 200

@students_bp.post("")
def create_student():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Request body must be valid JSON"}, 400

    name = data.get("name")
    age = data.get("age")
    if not isinstance(name, str) or not name.strip():
        return {"error": "name is required and must be a non-empty string"}, 400
    if not isinstance(age, int) or isinstance(age, bool) or age <= 0:
        return {"error": "age must be a positive integer"}, 400

    new_student = {
        "id": max((s["id"] for s in students), default=0) + 1,
        "name": name.strip(),
        "age": age
    }
    students.append(new_student)
    return {"message": "Student created successfully", "student": new_student}, 201
