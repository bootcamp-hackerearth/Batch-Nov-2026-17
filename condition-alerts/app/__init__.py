import logging
import os
from typing import Any

from dotenv import load_dotenv
from flask import Flask, Response, render_template,redirect
from flask_cors import CORS
from flask_migrate import Migrate
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException

from .config import CONFIGS, RuleSettings, utc_datetime
from .errors import APIError
from .models import db
from .routes import register_blueprints


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Configure Flask, database access, CORS and API error handling."""
    load_dotenv()
    name = os.getenv("FLASK_CONFIG", "development")
    if name not in CONFIGS:
        raise RuntimeError("Unknown FLASK_CONFIG")
    app = Flask(__name__)
    app.config.from_object(CONFIGS[name])
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL"),
        SECRET_KEY=os.getenv("SECRET_KEY"),
        AS_OF_TIME=utc_datetime(os.getenv("AS_OF_TIME", "2026-06-30 10:00:00")),
        RULE_SETTINGS=RuleSettings.from_env(),
    )
    if test_config:
        app.config.update(test_config)
    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Set DATABASE_URL in .env")
    app.logger.setLevel(logging.INFO)
    db.init_app(app)
    Migrate(app, db)
    origins = [
        s.strip()
        for s in os.getenv(
            "CORS_ORIGINS", "http://localhost:5001,http://127.0.0.1:5001"
        ).split(",")
        if s.strip()
    ]
    if "*" in origins:
        raise RuntimeError("Use explicit CORS origins, not *")
    CORS(app, resources={r"/api/*": {"origins": origins}})
    register_blueprints(app)

    def error_json(message: str, field: str | None = None) -> dict:
        """Return a common error shape across all APIs."""
        return {"error": {"message": message, "field": field}}

    @app.errorhandler(APIError)
    def api_error(error: APIError) -> tuple[dict, int]:
        db.session.rollback()
        return error_json(error.message, error.field), error.status

    @app.errorhandler(HTTPException)
    def http_error(error: HTTPException) -> Response:
        response = error.get_response()
        response.set_data(app.json.dumps(error_json(error.description)))
        response.content_type = "application/json"
        return response

    @app.errorhandler(SQLAlchemyError)
    def database_error(error: SQLAlchemyError) -> tuple[dict, int]:
        db.session.rollback()
        app.logger.exception("Database operation failed")
        return error_json("Database operation failed"), 500

    @app.errorhandler(Exception)
    def unexpected_error(error: Exception) -> tuple[dict, int]:
        db.session.rollback()
        app.logger.exception("Unexpected application error")
        return error_json("Internal server error"), 500

    
        # Frontend page routes

    @app.get("/")
    def home():
        return render_template("dashboard.html")

    @app.get("/assets")
    def assets_page():
        return render_template("assets.html")

    @app.get("/alerts")
    def alerts_page():
        return render_template("alerts.html")

    @app.get("/work-orders")
    def work_orders_page():
        return render_template("work_orders.html")

    @app.get("/sensor-health")
    def sensor_health_page():
        return render_template("sensor_health.html")

    @app.get("/detection-summary")
    def detection_summary_page():
        return render_template("detection_summary.html")

    return app
