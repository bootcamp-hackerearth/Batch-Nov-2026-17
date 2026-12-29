"""SQLite by default, plus an explicitly named isolated MySQL unit-test schema."""

import os
from datetime import datetime, timedelta
import pytest
from dotenv import load_dotenv
from sqlalchemy import inspect
from sqlalchemy.engine import make_url
from app import create_app
from app.models import db, Asset, Sensor, SensorReading, Threshold, FailureRecord

load_dotenv()
BASE = datetime(2026, 6, 1)
MYSQL_UNIT = os.getenv("MYSQL_UNIT_TEST_DATABASE_URL")


def checked_url(raw, expected_database):
    url = make_url(raw)
    if url.get_backend_name() != "mysql" or url.database != expected_database:
        raise RuntimeError(
            f"Test URL must point to the dedicated MySQL schema {expected_database}"
        )
    return raw


@pytest.fixture(params=["sqlite"] + (["mysql"] if MYSQL_UNIT else []))
def client(request):
    mysql = request.param == "mysql"
    url = (
        checked_url(MYSQL_UNIT, "condition_db_unit_test")
        if mysql
        else "sqlite:///:memory:"
    )
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": url,
            "AS_OF_TIME": BASE + timedelta(minutes=55),
        }
    )
    with app.app_context():
        if mysql and inspect(db.engine).get_table_names():
            pytest.fail(
                "condition_db_unit_test must be empty before unit tests; "
                "do not reuse project data"
            )
        db.create_all()
        try:
            asset = Asset(asset_id="A", name="Pump", asset_class="II", criticality="A")
            db.session.add(asset)
            db.session.flush()
            sensor = Sensor(
                sensor_id="S", asset=asset, indicator="vibration_rms", unit="mm/s"
            )
            db.session.add(sensor)
            db.session.add(
                Threshold(indicator="vibration_rms", asset_class="II", limit_value=7.1)
            )
            db.session.flush()
            for i, v in enumerate([7.2, 7.2, 7.2, -1]):
                db.session.add(
                    SensorReading(
                        sensor=sensor,
                        reading_time=BASE + timedelta(minutes=i * 10),
                        value=v,
                    )
                )
            db.session.add(
                FailureRecord(asset=asset, failed_at=BASE + timedelta(days=10))
            )
            db.session.commit()
            yield app.test_client()
        finally:
            db.session.rollback()
            if mysql:
                db.session.remove()
                db.drop_all()
            db.session.remove()
            db.engine.dispose()
