import logging
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException
from .config import CONFIGS, RuleSettings, utc_datetime
from .models import db
from .errors import APIError
from .routes import api

def create_app(test_config=None):
    load_dotenv()
    name = os.getenv("FLASK_CONFIG", "development")
    if name not in CONFIGS:
        raise RuntimeError("Unknown FLASK_CONFIG")
    app = Flask(__name__)
    app.config.from_object(CONFIGS[name])
    app.config.update(SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL"),
                      SECRET_KEY=os.getenv("SECRET_KEY"),
                      AS_OF_TIME=utc_datetime(os.getenv("AS_OF_TIME", "2026-06-30 10:00:00")),
                      RULE_SETTINGS=RuleSettings.from_env())
    if test_config:
        app.config.update(test_config)
    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Set DATABASE_URL in .env")
    app.logger.setLevel(logging.INFO)
    db.init_app(app)
    Migrate(app, db)
    origins = [s.strip() for s in os.getenv("CORS_ORIGINS",
               "http://localhost:5001,http://127.0.0.1:5001").split(",") if s.strip()]
    if "*" in origins:
        raise RuntimeError("Use explicit CORS origins, not *")
    CORS(app, resources={r"/api/*": {"origins": origins}})
    app.register_blueprint(api)

    def error_json(message, field=None):
        return {"error": {"message": message, "field": field}}

    @app.errorhandler(APIError)
    def api_error(error):
        db.session.rollback()
        return error_json(error.message, error.field), error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        response.set_data(app.json.dumps(error_json(error.description)))
        response.content_type = "application/json"
        return response

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        db.session.rollback()
        app.logger.exception("Database operation failed")
        return error_json("Database operation failed"), 500

    @app.errorhandler(Exception)
    def unexpected_error(error):
        db.session.rollback()
        app.logger.exception("Unexpected application error")
        return error_json("Internal server error"), 500

    return app
