from flask import Flask
from dotenv import load_dotenv
from .config import config_by_name

def create_app(config_name=None):
    load_dotenv()
    app = Flask(__name__)
    selected_config = config_name or "development"
    app.config.from_object(config_by_name[selected_config])

    from .students import students_bp
    app.register_blueprint(students_bp, url_prefix="/api/students")

    @app.get("/")
    def home():
        return {"message": "S2-T05 Flask App Factory is running"}

    return app
