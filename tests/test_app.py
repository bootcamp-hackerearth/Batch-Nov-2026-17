from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import StaticPool

from app import create_app
from app.config import Settings, load_settings
from app.models import Alert, Asset, Base, Failure, Reading, Sensor, Threshold, WorkOrder

T = datetime(2026, 6, 10, 8)


@pytest.fixture
def app():
    app = create_app("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(app.engine)
    app.db.add_all([Asset(asset_id="A1", name="Pump", asset_class="II", criticality="A"),
                    Sensor(sensor_id="S1", asset_id="A1", indicator="vibration_rms", unit="mm/s"),
                    Threshold(indicator="vibration_rms", asset_class="II", limit_value=7.1)])
    app.db.commit()
    return app


def load(app, values, start=T):
    app.db.add_all([Reading(sensor_id="S1", reading_time=start + timedelta(minutes=10 * i), value=v)
                    for i, v in enumerate(values)])
    app.db.commit()


def alerts(app):
    return app.db.query(Alert).all()


def _alert(**changes):
    values = dict(asset_id="A1", indicator="vibration_rms", alert_type="threshold",
                  first_reading_time=T, last_reading_time=T, raised_at=T, status="open")
    return Alert(**{**values, **changes})


def test_open_key_is_generated_and_unique_per_open_alert(app):
    app.db.add(_alert())
    app.db.commit()
    assert app.db.query(Alert).one().open_key == "A1|vibration_rms"
    app.db.add(_alert())
    with pytest.raises(IntegrityError):
        app.db.commit()
    app.db.rollback()
    # Once reviewed the key is NULL, so a new open alert for the same pair is allowed again.
    app.db.query(Alert).one().status = "false_alarm"
    app.db.commit()
    assert app.db.query(Alert).one().open_key is None
    app.db.add(_alert())
    app.db.commit()
    assert app.db.query(Alert).count() == 2


@pytest.mark.parametrize("bad", [
    lambda: Sensor(sensor_id="S9", asset_id="nope", indicator="current", unit="A"),
    lambda: Reading(sensor_id="nope", reading_time=T, value=1),
    lambda: Failure(asset_id="nope", failed_at=T),
    lambda: _alert(asset_id="nope"),
    lambda: _alert(alert_type="other"),
    lambda: _alert(status="closed"),
    lambda: _alert(work_order_id=99),
    lambda: WorkOrder(alert_id=99, asset_id="A1", priority="P1", created_at=T, due_by=T),
], ids=["sensor-fk", "reading-fk", "failure-fk", "alert-asset-fk", "alert-type-ck",
        "alert-status-ck", "alert-work-order-fk", "work-order-alert-fk"])
def test_database_rejects_rows_the_sql_schema_rejects(app, bad):
    app.db.add(bad())
    with pytest.raises(IntegrityError):
        app.db.commit()


@pytest.mark.parametrize("changes", [{"priority": "P9"}, {"status": "done"}])
def test_work_order_checks(app, changes):
    app.db.add(_alert())
    app.db.commit()
    values = dict(alert_id=1, asset_id="A1", priority="P1", created_at=T, due_by=T)
    app.db.add(WorkOrder(**{**values, **changes}))
    with pytest.raises(IntegrityError):
        app.db.commit()


def test_settings_defaults_and_env_overrides():
    assert load_settings({}) == Settings(3, 1.3, 30, 14)
    custom = load_settings({"CONSECUTIVE_READINGS": "2", "TREND_FACTOR": "1.5",
                            "SILENT_MINUTES": "45", "DETECTION_WINDOW_DAYS": "7"})
    assert custom == Settings(2, 1.5, 45, 7)
    assert load_settings({"SILENT_MINUTES": "  "}).silent_minutes == 30


@pytest.mark.parametrize("env", [{"CONSECUTIVE_READINGS": "x"}, {"TREND_FACTOR": "abc"},
                                 {"SILENT_MINUTES": "0"}, {"DETECTION_WINDOW_DAYS": "-1"},
                                 {"TREND_FACTOR": "0"}])
def test_invalid_settings_fail_fast(env):
    with pytest.raises(ValueError):
        load_settings(env)


def test_create_app_reads_settings_from_environment(monkeypatch):
    monkeypatch.setenv("SILENT_MINUTES", "10")
    assert create_app("sqlite://").config["SETTINGS"].silent_minutes == 10
