from flask import Flask, request, jsonify

app = Flask(__name__)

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

    student = {
        "id": next_id,
        "name": data["name"],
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

    student["name"] = data["name"]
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
