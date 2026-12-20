import logging
import os
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask
from sqlalchemy import create_engine, event
from sqlalchemy.orm import scoped_session, sessionmaker

from .config import load_settings


def create_app(database_url=None, settings=None, **engine_options):
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    app = Flask(__name__)
    app.config["AS_OF_TIME"] = datetime.fromisoformat(os.getenv("AS_OF_TIME", "2026-06-30 10:00:00"))
    app.config["SETTINGS"] = settings if settings is not None else load_settings()
    url = database_url or os.getenv("DATABASE_URL", "mysql+pymysql://user:password@localhost/condition_db")
    engine = create_engine(url, **engine_options)
    if engine.dialect.name == "sqlite":
        # SQLite ignores foreign keys unless asked, so tests would never exercise them.
        @event.listens_for(engine, "connect")
        def _foreign_keys_on(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")
    app.db = scoped_session(sessionmaker(engine))
    app.engine = engine

    app.teardown_appcontext(lambda _: app.db.remove())
    from .routes import bp
    app.register_blueprint(bp)
    return app
