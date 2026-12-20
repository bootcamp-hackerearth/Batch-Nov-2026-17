from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from config import DevelopmentConfig
from .extensions import db, migrate


def create_app(config_object=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config_object or DevelopmentConfig)
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(
    app,
    resources={r'/api/*': {'origins': '*'}},
    send_wildcard=True
)

    from . import models  # noqa: F401 - registers all SQLAlchemy models
    from .routes import api, web
    app.register_blueprint(api)
    app.register_blueprint(web)

    @app.errorhandler(404)
    def not_found(_error):
        if _error.__class__.__module__.startswith('werkzeug'):
            return jsonify({'error': 'Resource not found'}), 404
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({'error': 'Method not allowed'}), 405

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

    return app
