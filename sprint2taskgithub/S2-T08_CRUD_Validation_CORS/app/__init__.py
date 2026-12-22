from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from .students import students_bp


def create_app():
    app = Flask(__name__)

    # Allow the required frontend origin to call API endpoints.
    CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5001"]}})

    app.register_blueprint(students_bp, url_prefix="/api/students")

    @app.get("/")
    def home():
        return jsonify({"message": "S2-T08 Student CRUD API is running"})

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify({
            "success": False,
            "error": error.name,
            "message": error.description
        }), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unexpected application error")
        return jsonify({
            "success": False,
            "error": "Internal Server Error",
            "message": "An unexpected error occurred."
        }), 500

    return app
