from flask import Flask
from flask_cors import CORS


def create_app(config_object="config.DevelopmentConfig"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    missing = [k for k in app.config.get("REQUIRED", ()) if not app.config.get(k)]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    from app.errors import register_error_handlers
    from app.routes.students import students_bp
    register_error_handlers(app)
    app.register_blueprint(students_bp, url_prefix="/api/students")
    return app
