from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import StaticPool

from app import alerts as alerts_module
from app import create_app, rules
from app.config import Settings, load_settings
from app.alerts import confirm
from app.health import sensor_health
from app.models import Alert, Asset, Base, Failure, Reading, Sensor, Threshold, WorkOrder
from app.report import detection_summary
from app.rules import run_rules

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


def test_t01_threshold_raised_at_triggering_reading(app):
    load(app, [7.2] * 3)
    run_rules(app.db)
    [a] = alerts(app)
    assert a.raised_at == a.last_reading_time == T + timedelta(minutes=20)


def test_t02_not_enough_readings(app):
    load(app, [7.2, 7.2, 7.0])
    assert run_rules(app.db)["alerts_created"] == 0


def test_t03_no_duplicates_even_after_review(app):
    load(app, [7.2] * 6)
    run_rules(app.db)
    run_rules(app.db)
    confirm(app.db, 1)
    run_rules(app.db)
    assert len(alerts(app)) == 1


def test_t04_invalid_excluded(app):
    load(app, [7.2, -1, 7.2, None, 7.2])
    assert run_rules(app.db) == {"alerts_created": 0, "invalid_readings": 2}


@pytest.mark.parametrize("hour,expected", [(3.5, 1), (3.0, 0)])
def test_t05_t06_trend(app, hour, expected):
    load(app, [2.5] * 144 + [hour] * 6)
    assert run_rules(app.db)["alerts_created"] == expected


@pytest.mark.parametrize("minutes,status", [(35, "silent"), (30, "ok")])
def test_t07_silent(app, minutes, status):
    load(app, [2.0], T - timedelta(minutes=minutes))
    assert sensor_health(app.db, T)[0]["status"] == status


def test_t08_t09_work_order(app):
    load(app, [7.2] * 3)
    run_rules(app.db)
    order = confirm(app.db, 1, now=T)
    assert (order.priority, order.due_by) == ("P1", T + timedelta(days=1))
    assert app.test_client().post("/api/alerts/1/confirm").status_code == 409
    assert app.db.query(WorkOrder).count() == 1


def test_t10_detection(app):
    load(app, [7.2] * 3)
    run_rules(app.db)
    app.db.add_all([Failure(asset_id="A1", failed_at=datetime(2026, 6, 20)),
                    Failure(asset_id="A1", failed_at=datetime(2026, 6, 30))])
    app.db.commit()
    result = detection_summary(app.db)
    assert (result["detected"], result["failures"]) == (1, 2)


def test_api_endpoints_and_json_errors(app):
    load(app, [7.2] * 3)
    c = app.test_client()
    assert c.post("/api/rules/run", json={}).status_code == 200
    assert c.post("/api/rules/run", json={"from": "2026-07-01", "to": "2026-06-01"}).status_code == 422
    for url in ["/api/assets", "/api/alerts?status=open", "/api/health/sensors", "/api/report/detection",
                "/api/assets/A1/readings?indicator=vibration_rms"]:
        assert c.get(url).status_code == 200, url
    assert c.get("/api/alerts?status=x").status_code == 400
    assert c.get("/api/assets/zz/readings").status_code == 404
    assert c.post("/api/alerts/1/false-alarm", json={"reason": ""}).status_code == 422
    assert c.post("/api/alerts/1/false-alarm", json={"reason": "test run"}).status_code == 200
    assert c.post("/api/alerts/1/false-alarm", json={"reason": "again"}).status_code == 409
    missing = c.get("/api/nope")
    assert missing.status_code == 404 and "error" in missing.get_json()
    assert "error" in c.get("/api/alerts?status=x").get_json()


def test_threshold_rule_runs_before_trend(app):
    load(app, [2.5] * 144 + [7.5] * 6)
    run_rules(app.db)
    assert [a.alert_type for a in alerts(app)] == ["threshold"]


# --- Schema constraints: the ORM models must enforce what sql/dataset.sql enforces -------------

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


def test_alert_json_hides_open_key(app):
    app.db.add(_alert())
    app.db.commit()
    [item] = app.test_client().get("/api/alerts").get_json()
    assert "open_key" not in item and item["asset_id"] == "A1"


# --- Bad input gives 422, never 500 ---------------------------------------------------------------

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
    assert c.post("/api/alerts/1/false-alarm", json=body).status_code == 422


def test_malformed_json_body_is_422_and_missing_body_is_fine(app):
    load(app, [7.2] * 3)
    c = app.test_client()
    assert c.post("/api/rules/run", data="{not json", content_type="application/json").status_code == 422
    assert c.post("/api/rules/run").status_code == 200


@pytest.mark.parametrize("value", [123, ["2026-06-01"], "yesterday"])
def test_non_string_or_bad_dates_are_422(app, value):
    assert app.test_client().post("/api/rules/run", json={"from": value}).status_code == 422


# --- Work order times are UTC --------------------------------------------------------------------

def test_work_order_uses_utc_not_server_local_time(app, monkeypatch):
    utc_now = datetime(2026, 6, 30, 12, 47, 30, 123456, tzinfo=timezone.utc)

    class IndiaServer(datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:  # naive local time on a server running on IST (UTC+5:30)
                return (utc_now + timedelta(hours=5, minutes=30)).replace(tzinfo=None)
            return utc_now.astimezone(tz)

    monkeypatch.setattr(alerts_module, "datetime", IndiaServer)
    load(app, [7.2] * 3)
    run_rules(app.db)
    order = confirm(app.db, 1)
    assert order.created_at == datetime(2026, 6, 30, 12, 47, 30)
    assert order.due_by == datetime(2026, 7, 1, 12, 47, 30)


# --- Overlapping rule runs ------------------------------------------------------------------------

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


# --- Settings (TDD section 19) --------------------------------------------------------------------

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


def test_silent_minutes_setting(app):
    load(app, [2.0], T - timedelta(minutes=35))
    assert sensor_health(app.db, T, Settings(silent_minutes=40))[0]["status"] == "ok"
    assert sensor_health(app.db, T, Settings(silent_minutes=30))[0]["status"] == "silent"


def test_detection_window_setting(app):
    load(app, [7.2] * 3)
    run_rules(app.db)  # alert raised 10 June 08:20
    app.db.add(Failure(asset_id="A1", failed_at=datetime(2026, 6, 20)))
    app.db.commit()
    assert detection_summary(app.db)["detected"] == 1
    assert detection_summary(app.db, Settings(detection_window_days=5))["detected"] == 0


def test_routes_use_app_settings():
    app = create_app("sqlite://", settings=Settings(silent_minutes=5), poolclass=StaticPool)
    Base.metadata.create_all(app.engine)
    app.db.add(Asset(asset_id="A1", name="Pump", asset_class="II", criticality="A"))
    app.db.commit()
    app.db.add(Sensor(sensor_id="S1", asset_id="A1", indicator="vibration_rms", unit="mm/s"))
    app.db.commit()
    app.db.add(Reading(sensor_id="S1", reading_time=datetime(2026, 6, 30, 9, 50), value=2.0))
    app.db.commit()
    [s] = app.test_client().get("/api/health/sensors").get_json()
    assert s["status"] == "silent"  # 10 minutes old, limit 5 (as-of 2026-06-30 10:00)


# --- Sensor health reads one grouped row per sensor, not every reading -----------------------

def test_sensor_health_uses_one_grouped_query(app):
    load(app, [2.0] * 50)
    statements = []
    event.listen(app.engine, "before_cursor_execute", lambda c, cur, stmt, *a: statements.append(stmt.lower()))
    sensor_health(app.db, T + timedelta(minutes=500))
    reading_queries = [q for q in statements if "from sensor_reading" in q]
    assert len(reading_queries) == 1 and "max(" in reading_queries[0] and "group by" in reading_queries[0]


def test_sensor_health_matches_valid_reading_rules(app):
    # Valid readings at 08:00 and 08:10 only; the -1 and the empty value are not readings,
    # and 08:40 is after the as-of time in the first check.
    load(app, [2.0, 2.0, -1.0, None, 2.0], T)
    assert sensor_health(app.db, T + timedelta(minutes=35))[0]["last_reading_time"] == T + timedelta(minutes=10)
    app.db.query(Reading).filter(Reading.reading_time == T + timedelta(minutes=40)).delete()
    app.db.add(Reading(sensor_id="S1", reading_time=T + timedelta(minutes=40), value=-5))
    app.db.commit()
    # Invalid 08:40 value does not keep the sensor alive: last valid is 08:10, 35 minutes before 08:45.
    assert sensor_health(app.db, T + timedelta(minutes=45))[0]["status"] == "silent"
    # A sensor that only ever sent invalid values has no last reading and is silent.
    app.db.query(Reading).delete()
    load(app, [-1.0, None])
    assert sensor_health(app.db, T)[0] == {"sensor_id": "S1", "asset_id": "A1",
                                           "last_reading_time": None, "status": "silent"}


# --- Sensor isolation: readings from different sensors must never form one breach ---

def add_second_vibration_sensor(app):
    app.db.add(Sensor(sensor_id="S2", asset_id="A1", indicator="vibration_rms", unit="mm/s"))
    app.db.commit()


def test_threshold_does_not_combine_different_sensors(app):
    add_second_vibration_sensor(app)
    app.db.add_all([
        Reading(sensor_id="S1", reading_time=T, value=7.5),
        Reading(sensor_id="S2", reading_time=T + timedelta(minutes=10), value=7.8),
        Reading(sensor_id="S1", reading_time=T + timedelta(minutes=20), value=8.0),
    ])
    app.db.commit()
    assert run_rules(app.db)["alerts_created"] == 0
    assert alerts(app) == []


def test_threshold_detects_breach_despite_other_sensor_readings(app):
    add_second_vibration_sensor(app)
    load(app, [7.5, 7.8, 8.0])
    app.db.add_all([
        Reading(sensor_id="S2", reading_time=T + timedelta(minutes=10 * i), value=2.0)
        for i in range(3)
    ])
    app.db.commit()
    assert run_rules(app.db)["alerts_created"] == 1
    [alert] = alerts(app)
    assert alert.first_reading_time == T
    assert alert.raised_at == T + timedelta(minutes=20)


def test_earliest_threshold_event_preserves_one_open_alert_per_pair(app):
    add_second_vibration_sensor(app)
    load(app, [7.5] * 3, T + timedelta(hours=1))
    app.db.add_all([
        Reading(sensor_id="S2", reading_time=T + timedelta(minutes=10 * i), value=8.0)
        for i in range(3)
    ])
    app.db.commit()
    assert run_rules(app.db)["alerts_created"] == 1
    [alert] = alerts(app)
    assert alert.raised_at == T + timedelta(minutes=20)
    assert run_rules(app.db)["alerts_created"] == 0


def test_trend_does_not_combine_different_sensors(app):
    add_second_vibration_sensor(app)
    load(app, [2.0] * 144)
    app.db.add_all([
        Reading(sensor_id="S2", reading_time=T + timedelta(minutes=10 * (144 + i)), value=3.0)
        for i in range(6)
    ])
    app.db.commit()
    assert run_rules(app.db)["alerts_created"] == 0


def test_readings_filter_preserves_existing_api_and_invalid_count(app):
    from app.data import read_readings

    add_second_vibration_sensor(app)
    load(app, [7.5, 7.5, 7.5])
    app.db.add_all([
        Reading(sensor_id="S2", reading_time=T, value=2.0),
        Reading(sensor_id="S2", reading_time=T + timedelta(minutes=10), value=-1.0),
    ])
    app.db.commit()
    rows, invalid = read_readings(app.db, "A1", "vibration_rms", sensor_id="S1")
    assert len(rows) == 3 and invalid == []
    rows, invalid = read_readings(app.db, "A1", "vibration_rms", sensor_id="S2")
    assert rows == [(T, 2.0)]
    assert invalid == [T + timedelta(minutes=10)]
    response = app.test_client().get("/api/assets/A1/readings?indicator=vibration_rms")
    assert response.status_code == 200
    assert len(response.get_json()) == 4
    assert run_rules(app.db) == {"alerts_created": 1, "invalid_readings": 1}


# --- Asset health: an asset without sensors is not monitored ---

@pytest.mark.parametrize("has_open_alert", [False, True])
def test_asset_without_sensors_is_silent(app, has_open_alert):
    from app.health import asset_health

    load(app, [2.0])
    app.db.add(Asset(asset_id="A2", name="Unmonitored fan", asset_class="II", criticality="B"))
    app.db.commit()
    if has_open_alert:
        app.db.add(_alert(asset_id="A2"))
        app.db.commit()

    states = {a["asset_id"]: a["health"] for a in asset_health(app.db, T)}
    assert states == {"A1": "ok", "A2": "silent"}
    response = app.test_client().get("/api/assets")
    assert response.status_code == 200
    assert {a["asset_id"]: a["health"] for a in response.get_json()}["A2"] == "silent"


@pytest.mark.parametrize("value,has_open_alert,expected", [
    (None, False, "silent"),
    (None, True, "silent"),
    (2.0, False, "ok"),
    (2.0, True, "watch"),
])
def test_monitored_asset_health_precedence(app, value, has_open_alert, expected):
    from app.health import asset_health

    load(app, [value])
    if has_open_alert:
        app.db.add(_alert())
        app.db.commit()
    assert asset_health(app.db, T)[0]["health"] == expected


# --- False-alarm reasons must be non-empty strings, not coerced JSON values ---

@pytest.mark.parametrize("reason", [123, 1.5, 0, True, False, ["sensor issue"],
                                    [], {"cause": "noise"}, {}, None, "", "   ", "x" * 201])
def test_false_alarm_rejects_invalid_reason_without_changing_alert(app, reason):
    app.db.add(_alert())
    app.db.commit()

    response = app.test_client().post("/api/alerts/1/false-alarm", json={"reason": reason})
    assert response.status_code == 422
    assert "error" in response.get_json()
    alert = app.db.get(Alert, 1)
    assert alert.status == "open"
    assert alert.false_alarm_reason is None


@pytest.mark.parametrize("reason,stored", [("  Sensor calibration  ", "Sensor calibration"),
                                          ("x", "x"), ("x" * 200, "x" * 200)])
def test_false_alarm_accepts_valid_string_and_trims_whitespace(app, reason, stored):
    app.db.add(_alert())
    app.db.commit()

    response = app.test_client().post("/api/alerts/1/false-alarm", json={"reason": reason})
    assert response.status_code == 200
    alert = app.db.get(Alert, 1)
    assert alert.status == "false_alarm"
    assert alert.false_alarm_reason == stored


def test_false_alarm_rejects_missing_reason(app):
    app.db.add(_alert())
    app.db.commit()
    response = app.test_client().post("/api/alerts/1/false-alarm", json={})
    assert response.status_code == 422
    assert app.db.get(Alert, 1).status == "open"
