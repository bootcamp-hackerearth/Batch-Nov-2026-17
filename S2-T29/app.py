from flask_migrate import Migrate
from flask import Flask, jsonify, request, Blueprint
from flask_cors import CORS
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from config import Config
from models import db, Author, Book, Member, Student

migrate = Migrate()

api = Blueprint("api", __name__, url_prefix="/api")


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    CORS(app, origins=["http://localhost:5001"])
    app.register_blueprint(api)

    return app


resources = {
    "authors": (
        Author,
        {"name": 100}
    ),

    "books": (
        Book,
        {
            "title": 200,
            "isbn": 13,
            "author_id": None,
            "genre": 50
        }
    ),

    "members": (
        Member,
        {
            "name": 100,
            "email": 120
        }
    ),

    "students": (
        Student,
        {
            "name": 100,
            "email": 120,
            "course": 100
        }
    )
}


def validate(data, fields, partial=False):
    if not isinstance(data, dict) or not data:
        return "Provide a JSON object with the required fields."

    for field in data:
        if field not in fields:
            return f"Unknown field: {field}"

    for field, max_length in fields.items():
        if field not in data:
            if partial:
                continue
            return f"{field} is required."

        value = data[field]

        if field == "author_id":
            if type(value) is not int or value < 1:
                return "author_id must be a positive integer."
            if db.session.get(Author, value) is None:
                return "Author does not exist."
        else:
            if not isinstance(value, str) or not value.strip():
                return f"{field} must be a non-empty string."
            if len(value.strip()) > max_length:
                return f"{field} must not exceed {max_length} characters."
            data[field] = value.strip()

    return None


@api.route("/<resource>", methods=["GET", "POST"])
def collection(resource):
    if resource not in resources:
        return jsonify({"error": "Resource not found"}), 404

    model, fields = resources[resource]

    if request.method == "GET":
        records = db.session.execute(
            select(model).order_by(model.id)
        ).scalars().all()
        return jsonify([record.to_dict() for record in records]), 200

    data = request.get_json(silent=True)
    error = validate(data, fields)
    if error:
        return jsonify({"error": error}), 400

    record = model(**data)
    db.session.add(record)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Duplicate or invalid record"}), 409

    return jsonify(record.to_dict()), 201


@api.route("/<resource>/<int:record_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
def detail(resource, record_id):
    if resource not in resources:
        return jsonify({"error": "Resource not found"}), 404

    model, fields = resources[resource]
    record = db.session.get(model, record_id)

    if record is None:
        return jsonify({"error": "Record not found"}), 404

    if request.method == "GET":
        return jsonify(record.to_dict()), 200

    if request.method == "DELETE":
        db.session.delete(record)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "Record is referenced by another record"}), 409
        return "", 204

    data = request.get_json(silent=True)
    error = validate(data, fields, partial=request.method == "PATCH")

    if error:
        return jsonify({"error": error}), 400

    for field, value in data.items():
        setattr(record, field, value)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Duplicate or invalid record"}), 409

    return jsonify(record.to_dict()), 200


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)