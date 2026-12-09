from flask import Flask, jsonify, request


def create_app():

    app = Flask(__name__)

    students = []

    @app.route("/")
    def home():
        return "Hello, Flask!"

    @app.route("/students", methods=["GET"])
    def get_students():
        return jsonify(students), 200

    @app.route("/students", methods=["POST"])
    def add_student():

        if not request.is_json:
            return jsonify({
                "error": "Content-Type must be application/json"
            }), 415

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "A valid JSON object is required"
            }), 400

        student_id = data.get("id")
        name = data.get("name")

        if type(student_id) is not int or student_id <= 0:
            return jsonify({
                "error": "ID must be a positive integer"
            }), 400

        if not isinstance(name, str) or not name.strip():
            return jsonify({
                "error": "Name is required"
            }), 400

        for student in students:
            if student["id"] == student_id:
                return jsonify({
                    "error": "Student ID already exists"
                }), 409

        new_student = {
            "id": student_id,
            "name": name.strip()
        }

        students.append(new_student)

        return jsonify({
            "message": "Student created successfully",
            "student": new_student
        }), 201

    return app
