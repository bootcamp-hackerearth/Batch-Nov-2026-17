from flask import Flask, jsonify, request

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
    data = request.get_json()

    students.append(data)

    return jsonify(data), 201