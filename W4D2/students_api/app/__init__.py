from flask import Flask


def create_app(config_object="config.DevelopmentConfig"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    missing = [k for k in app.config.get("REQUIRED", ()) if not app.config.get(k)]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

    from app.routes.students import students_bp
    app.register_blueprint(students_bp, url_prefix="/api/students")
    return app
