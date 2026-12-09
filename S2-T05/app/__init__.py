import os

from flask import Flask
from dotenv import load_dotenv

from .config import config_map
from .blueprints.students import students_bp


def create_app(config_name=None):

    # Load environment variables
    load_dotenv()

    # Select application environment
    if config_name is None:
        config_name = os.getenv("APP_ENV", "development")

    # Validate configuration name
    if config_name not in config_map:
        raise ValueError(
            f"Invalid application environment: {config_name}"
        )

    # Create Flask application
    app = Flask(__name__)

    # Load selected configuration
    app.config.from_object(config_map[config_name])

    # Load external configuration
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["APP_ENV"] = config_name

    # Initialize application-specific storage
    app.extensions["students"] = []

    # Register students Blueprint
    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )

    @app.route("/")
    def home():
        return "Hello, Flask!"

    return app
