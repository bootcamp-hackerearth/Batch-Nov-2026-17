from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import StaticPool

from app import create_app, rules
from app.config import Settings, load_settings
from app.models import Alert, Asset, Base, Failure, Reading, Sensor, Threshold, WorkOrder

T = datetime(2026, 6, 10, 8)

from app.rules import run_rules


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


def test_t01_threshold_raised_at_triggering_reading(app):
    load(app, [7.2] * 3)
    run_rules(app.db)
    [a] = alerts(app)
    assert a.raised_at == a.last_reading_time == T + timedelta(minutes=20)


def test_t02_not_enough_readings(app):
    load(app, [7.2, 7.2, 7.0])
    assert run_rules(app.db)["alerts_created"] == 0


def test_t03_no_duplicates_while_open(app):
    load(app, [7.2] * 6)
    run_rules(app.db)
    run_rules(app.db)
    assert len(alerts(app)) == 1


def test_t04_invalid_excluded(app):
    load(app, [7.2, -1, 7.2, None, 7.2])
    assert run_rules(app.db) == {"alerts_created": 0, "invalid_readings": 2}


@pytest.mark.parametrize("hour,expected", [(3.5, 1), (3.0, 0)])
def test_t05_t06_trend(app, hour, expected):
    load(app, [2.5] * 144 + [hour] * 6)
    assert run_rules(app.db)["alerts_created"] == expected


def test_api_endpoints_and_json_errors(app):
    load(app, [7.2] * 3)
    c = app.test_client()
    assert c.post("/api/rules/run", json={}).status_code == 200
    assert c.post("/api/rules/run", json={"from": "2026-07-01", "to": "2026-06-01"}).status_code == 422
    assert c.get("/api/assets/zz/readings").status_code == 404
    assert c.get("/api/assets/A1/readings?indicator=vibration_rms").status_code == 200
    missing = c.get("/api/nope")
    assert missing.status_code == 404 and "error" in missing.get_json()


def test_threshold_rule_runs_before_trend(app):
    load(app, [2.5] * 144 + [7.5] * 6)
    run_rules(app.db)
    assert [a.alert_type for a in alerts(app)] == ["threshold"]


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


@pytest.mark.parametrize("value", ["2026-06-01T00:00:00Z", "2026-06-01T00:00:00+05:30", "2026-06-01T00:00:00+00:00"])
def test_time_zone_aware_dates_are_422(app, value):
    load(app, [7.2] * 3)
    c = app.test_client()
    for key in ("from", "to"):
        assert c.post("/api/rules/run", json={key: value}).status_code == 422
        r = c.get("/api/assets/A1/readings", query_string={"indicator": "vibration_rms", key: value})
        assert r.status_code == 422 and "time zone" in r.get_json()["error"]
    assert app.db.query(Alert).count() == 0


@pytest.mark.parametrize("body", [[1], [{"from": "2026-06-01"}], "text", 5, True])
def test_body_must_be_an_object(app, body):
    c = app.test_client()
    assert c.post("/api/rules/run", json=body).status_code == 422


def test_malformed_json_body_is_422_and_missing_body_is_fine(app):
    load(app, [7.2] * 3)
    c = app.test_client()
    assert c.post("/api/rules/run", data="{not json", content_type="application/json").status_code == 422
    assert c.post("/api/rules/run").status_code == 200


@pytest.mark.parametrize("value", [123, ["2026-06-01"], "yesterday"])
def test_non_string_or_bad_dates_are_422(app, value):
    assert app.test_client().post("/api/rules/run", json={"from": value}).status_code == 422


def test_overlapping_run_skips_the_conflict_and_keeps_other_alerts(app, monkeypatch):
    app.db.add_all([Asset(asset_id="A2", name="Fan", asset_class="II", criticality="B"),
                    Sensor(sensor_id="S2", asset_id="A2", indicator="vibration_rms", unit="mm/s")])
    app.db.commit()
    load(app, [7.2] * 3)
    app.db.add_all([Reading(sensor_id="S2", reading_time=T + timedelta(days=1, minutes=10 * i), value=7.2)
                    for i in range(3)])
    app.db.commit()

    original, raced = rules.threshold_events, []

    def racing(rows, limit, consecutive=3):
        # Another run raises the alert for A1 after this run has checked and before it inserts.
        if rows[0][0] == T and not raced:
            raced.append(True)
            app.db.add(_alert(alert_type="threshold", first_reading_time=T, last_reading_time=T, raised_at=T))
            app.db.commit()
        return original(rows, limit, consecutive)

    monkeypatch.setattr(rules, "threshold_events", racing)
    assert run_rules(app.db)["alerts_created"] == 1
    assert sorted(a.asset_id for a in alerts(app)) == ["A1", "A2"]


def test_each_pair_is_committed_on_its_own(app):
    app.db.add_all([Asset(asset_id="A2", name="Fan", asset_class="II", criticality="B"),
                    Sensor(sensor_id="S2", asset_id="A2", indicator="vibration_rms", unit="mm/s")])
    app.db.commit()
    load(app, [7.2] * 3)
    app.db.add_all([Reading(sensor_id="S2", reading_time=T + timedelta(minutes=10 * i), value=7.2)
                    for i in range(3)])
    app.db.commit()
    commits = []
    event.listen(app.engine, "commit", lambda conn: commits.append(1))
    assert run_rules(app.db)["alerts_created"] == 2
    assert len(commits) == 2


def test_other_integrity_errors_are_not_swallowed(app, monkeypatch):
    load(app, [7.2] * 3)
    # A CHECK violation is a real bug, not an overlapping run, so it must surface.
    monkeypatch.setattr(rules, "threshold_events", lambda *a: iter([("bogus", T, T)]))
    with pytest.raises(IntegrityError):
        run_rules(app.db)
    app.db.rollback()
    assert alerts(app) == []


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


def test_consecutive_readings_setting(app):
    load(app, [7.2, 7.2, 7.0])
    assert run_rules(app.db, settings=Settings(consecutive_readings=3))["alerts_created"] == 0
    assert run_rules(app.db, settings=Settings(consecutive_readings=2))["alerts_created"] == 1


def test_trend_factor_setting(app):
    load(app, [2.5] * 144 + [3.0] * 6)
    assert run_rules(app.db)["alerts_created"] == 0
    assert run_rules(app.db, settings=Settings(trend_factor=1.1))["alerts_created"] == 1
