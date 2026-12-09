from flask import Flask
from .blueprints.students import students_bp


def create_app():

    app = Flask(__name__)

    # Initialize application-specific storage
    app.extensions["students"] = []

    # Register the students Blueprint
    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )

    @app.route("/")
    def home():
        return "Hello, Flask!"

    return app
