from flask import Flask, jsonify
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from flask_cors import CORS
from .config import Config
from .extensions import db, migrate
from . import models
from .routes import api


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    origins = app.config.get("CORS_ORIGINS", "*")
    if isinstance(origins, str) and origins != "*":
        origins = [item.strip() for item in origins.split(",") if item.strip()]
    CORS(app, resources={r"/api/*": {"origins": origins}})
    db.init_app(app)
    migrate.init_app(app, db)
    # Support both documented URL styles to avoid Postman prefix mismatches.
    app.register_blueprint(api, url_prefix="/api")
    app.register_blueprint(api, url_prefix="/api/v1", name="api_v1")

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "ok", "database": "connected", "service": "MFG-CP-05"}), 200
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify({"status": "error", "database": "unavailable", "service": "MFG-CP-05"}), 503
        finally:
            db.session.remove()

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "resource_not_found"}), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return jsonify({"error": "internal_server_error"}), 500

    return app
