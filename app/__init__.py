"""Application factory: create_app() builds the Flask app."""
import re

import click
from flask import Flask
from sqlalchemy import event
from sqlalchemy.engine import Engine

import config
from app.errors import register_error_handlers
from app.extensions import db, migrate


@event.listens_for(Engine, "connect")
def _sqlite_foreign_keys(connection, _record):
    """SQLite (used only by the unit tests) ignores foreign keys unless asked. MySQL always enforces them."""
    if connection.__class__.__module__.startswith("sqlite3"):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_app(test_config=None):
    app = Flask(__name__)
    app.json.sort_keys = False
    app.config["SQLALCHEMY_DATABASE_URI"] = config.DATABASE_URL
    for name in dir(config):                       # AS_OF_TIME, TREND_FACTOR, ... become app.config values
        if name.isupper() and name not in ("DATABASE_URL",):
            app.config[name] = getattr(config, name)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.crud import crud
    from app.pages import pages
    from app.routes import api
    app.register_blueprint(api, url_prefix="/api")
    app.register_blueprint(crud, url_prefix="/api")          # asset create / read / update / delete
    app.register_blueprint(pages)
    register_error_handlers(app)
    register_commands(app)
    return app


def register_commands(app):
    @app.cli.command("load-data")
    def load_data():
        """Load the provided dataset rows into the tables (use after `flask db upgrade` on an empty database)."""
        from app.models import Asset
        if Asset.query.count():
            click.echo("The tables already contain data. Nothing loaded.")
            return
        text = app.config["DATASET_FILE"].read_text(encoding="utf-8")
        text = "\n".join(line for line in text.splitlines() if not line.strip().startswith("--"))
        inserts = [s.strip() for s in re.split(r";\s*\n", text) if s.strip().upper().startswith("INSERT INTO")]
        connection = db.session.connection()
        for statement in inserts:
            connection.exec_driver_sql(statement)
        db.session.commit()
        click.echo(f"Loaded {len(inserts)} INSERT statements from sql/dataset.sql.")

    @app.cli.command("clear-alerts")
    def clear_alerts():
        """Delete all alerts and work orders (handy before a demo or a fresh rules run)."""
        from app.models import Alert, WorkOrder
        Alert.query.update({Alert.work_order_id: None})
        WorkOrder.query.delete()
        Alert.query.delete()
        db.session.commit()
        click.echo("Alerts and work orders deleted.")
