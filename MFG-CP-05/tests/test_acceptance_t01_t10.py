"""Tests aligned to MFG-CP-05 TDD v1.1.

Section 1 : T-01 .. T-10 exactly as listed in TDD section 17 (same IDs, same values).
Section 2 : API contract checks for TDD section 14 that T-01..T-10 do not cover.
Section 3 : Design-decision tests (behaviour the TDD leaves open).

Uses the shared `client` fixture from conftest.py (SQLite in memory).
"""
from datetime import datetime, timedelta

import pytest

from app.extensions import db
from app.models import Alert, Asset, FailureRecord, Sensor, SensorReading, Threshold, WorkOrder

IND = "vibration_rms"


# --------------------------------------------------------------------------- helpers
def seed(criticality="A", with_current_sensor=False):
    """Class II asset A1 with a vibration sensor S1 and the class II vibration limit 7.1.

    with_current_sensor adds sensor S2 (indicator 'current'). There is no threshold for
    'current', so only the trend rule can fire on it.
    """
    db.session.add(Asset(asset_id="A1", name="Test Pump", asset_class="II",
                         criticality=criticality, zone="Z1"))
    db.session.add(Sensor(sensor_id="S1", asset_id="A1", indicator=IND, unit="mm/s"))
    if with_current_sensor:
        db.session.add(Sensor(sensor_id="S2", asset_id="A1", indicator="current", unit="A"))
    db.session.add(Threshold(indicator=IND, asset_class="II", limit_value=7.1))
    db.session.commit()


def add_readings(sensor_id, start, values, step_minutes=10):
    db.session.add_all([
        SensorReading(sensor_id=sensor_id,
                      reading_time=start + timedelta(minutes=step_minutes * i), value=v)
        for i, v in enumerate(values)
    ])
    db.session.commit()


def add_alert(status="open", asset_id="A1", when=datetime(2026, 6, 1, 10)):
    alert = Alert(asset_id=asset_id, indicator=IND, alert_type="threshold",
                  first_reading_time=when, raised_at=when, status=status)
    db.session.add(alert)
    db.session.commit()
    return alert.alert_id


def freeze_alert_clock(monkeypatch, moment):
    """confirm_alert() calls utcnow() imported into app.alerts; patch that name."""
    monkeypatch.setattr("app.alerts.utcnow", lambda: moment)


# =========================================================================== SECTION 1
# TDD section 17 - T-01 .. T-10
# ===========================================================================

def test_t01_threshold_alert_three_readings_of_7_2(client):
    """T-01: class II asset, 3 vibration readings of 7.2 in a row -> one threshold alert."""
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 1, 10), [7.2, 7.2, 7.2])
    result = client.post("/api/rules/run")
    assert result.status_code == 200
    assert {"alerts_created", "invalid_readings"} <= set(result.json)
    assert result.json["alerts_created"] == 1
    with client.application.app_context():
        alert = Alert.query.one()
        assert alert.alert_type == "threshold"
        assert alert.status == "open"
        assert alert.first_reading_time == datetime(2026, 6, 1, 10, 0)


def test_t02_not_enough_readings_two_of_7_2_then_7_0(client):
    """T-02: 2 readings of 7.2, then 7.0 -> no alert."""
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 1, 10), [7.2, 7.2, 7.0])
    assert client.post("/api/rules/run").json["alerts_created"] == 0
    with client.application.app_context():
        assert Alert.query.count() == 0


def test_t03_no_duplicate_open_alert_when_rules_run_twice(client):
    """T-03: rules run twice on data that breaks the limit -> one open alert."""
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 1, 10), [7.2, 7.2, 7.2])
    assert client.post("/api/rules/run").json["alerts_created"] == 1
    assert client.post("/api/rules/run").json["alerts_created"] == 0
    with client.application.app_context():
        assert Alert.query.filter_by(asset_id="A1", indicator=IND, status="open").count() == 1


def test_t04_invalid_reading_excluded_and_counted(client):
    """T-04: vibration reading of -1 in the window -> not used; invalid count is 1."""
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 1, 10), [3.0, -1, 3.2])
    # counted by the rule run
    assert client.post("/api/rules/run").json["invalid_readings"] == 1
    # and excluded from the readings endpoint
    response = client.get(
        "/api/assets/A1/readings?indicator=vibration_rms"
        "&from=2026-06-01T00:00:00&to=2026-06-02T00:00:00"
    )
    assert response.status_code == 200
    assert [row["value"] for row in response.json] == [3.0, 3.2]
    assert response.headers["X-Invalid-Readings"] == "1"


def test_t05_trend_alert_hour_mean_14_vs_day_mean_10(client):
    """T-05: hour mean 14.0 and previous 24-hour mean 10.0 -> one trend alert (14.0 > 1.3 x 10.0).

    Uses the 'current' indicator: it has no threshold row, so the threshold rule cannot
    also fire (10.0 and 14.0 would both exceed the vibration limit of 7.1).
    """
    with client.application.app_context():
        seed(with_current_sensor=True)
        add_readings("S2", datetime(2026, 6, 1), [10.0] * 144 + [14.0] * 6)
    result = client.post("/api/rules/run")
    assert result.json["alerts_created"] == 1
    with client.application.app_context():
        alert = Alert.query.one()
        assert alert.alert_type == "trend"
        assert alert.indicator == "current"
        assert alert.first_reading_time == datetime(2026, 6, 1) + timedelta(minutes=144 * 10)


def test_t06_trend_not_triggered_hour_mean_12_vs_day_mean_10(client):
    """T-06: hour mean 12.0 and previous 24-hour mean 10.0 -> no trend alert (12.0 < 13.0)."""
    with client.application.app_context():
        seed(with_current_sensor=True)
        add_readings("S2", datetime(2026, 6, 1), [10.0] * 144 + [12.0] * 6)
    assert client.post("/api/rules/run").json["alerts_created"] == 0
    with client.application.app_context():
        assert Alert.query.count() == 0


def test_t07_silent_sensor_latest_reading_35_minutes_old(client):
    """T-07: as-of 10:00, latest reading 09:25 -> sensor silent (35 min is over 30)."""
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 1, 9, 25), [3.0])
    response = client.get("/api/health/sensors?as_of=2026-06-01T10:00:00")
    assert response.status_code == 200
    body = response.json
    assert isinstance(body, list)                      # TDD section 14: flat array
    assert body[0]["sensor_id"] == "S1"
    assert body[0]["last_reading_time"] == "2026-06-01 09:25:00"
    assert body[0]["status"] == "silent"
    # asset health follows: silent if any sensor is silent
    assets = client.get("/api/assets?as_of=2026-06-01T10:00:00").json
    assert assets[0]["health"] == "silent"


def test_t08_work_order_due_next_day_10_00_for_criticality_a(client, monkeypatch):
    """T-08: confirm an alert on a criticality A asset at 10:00 -> due_by is next day 10:00 (P1)."""
    freeze_alert_clock(monkeypatch, datetime(2026, 6, 1, 10, 0))
    with client.application.app_context():
        seed(criticality="A")
        alert_id = add_alert()
    response = client.post(f"/api/alerts/{alert_id}/confirm")
    assert response.status_code == 201
    assert {"work_order_id", "priority", "due_by"} <= set(response.json)
    assert response.json["priority"] == "P1"
    assert response.json["due_by"] == "2026-06-02 10:00:00"
    with client.application.app_context():
        order = WorkOrder.query.one()
        assert order.due_by == datetime(2026, 6, 2, 10, 0)
        assert db.session.get(Alert, alert_id).work_order_id == order.work_order_id


@pytest.mark.parametrize("criticality, priority, due", [
    ("B", "P2", datetime(2026, 6, 4, 10, 0)),    # +72 h
    ("C", "P3", datetime(2026, 6, 8, 10, 0)),    # +168 h
])
def test_t08_work_order_priority_and_due_time_for_b_and_c(client, monkeypatch, criticality, priority, due):
    """Section 15 mapping for the other criticalities (A is T-08 above)."""
    freeze_alert_clock(monkeypatch, datetime(2026, 6, 1, 10, 0))
    with client.application.app_context():
        seed(criticality=criticality)
        alert_id = add_alert()
    response = client.post(f"/api/alerts/{alert_id}/confirm")
    assert response.status_code == 201
    assert response.json["priority"] == priority
    with client.application.app_context():
        assert WorkOrder.query.one().due_by == due


def test_t09_confirming_twice_gives_409_and_only_one_work_order(client):
    """T-09: confirm the same alert twice -> second request 409; one work order exists."""
    with client.application.app_context():
        seed()
        alert_id = add_alert()
    assert client.post(f"/api/alerts/{alert_id}/confirm").status_code == 201
    assert client.post(f"/api/alerts/{alert_id}/confirm").status_code == 409
    with client.application.app_context():
        assert WorkOrder.query.filter_by(alert_id=alert_id).count() == 1
        assert WorkOrder.query.count() == 1
        assert db.session.get(Alert, alert_id).status == "confirmed"


def test_t10_detection_summary_one_of_two_failures_detected(client):
    """T-10: failure on 20 June; alert on 10 June; no alert for a second failure -> 1 of 2."""
    with client.application.app_context():
        seed()
        db.session.add(Asset(asset_id="A2", name="Second asset", asset_class="I", criticality="B"))
        db.session.add_all([
            FailureRecord(asset_id="A1", failed_at=datetime(2026, 6, 20, 10), failure_mode="bearing"),
            FailureRecord(asset_id="A2", failed_at=datetime(2026, 6, 22, 10), failure_mode="motor"),
        ])
        db.session.commit()
        add_alert(when=datetime(2026, 6, 10, 10))
    response = client.get("/api/report/detection")
    assert response.status_code == 200
    assert {"failures", "detected", "alerts_per_asset_per_week"} <= set(response.json)
    assert response.json["detected"] == 1
    assert response.json["failures"] == 2


# =========================================================================== SECTION 2
# TDD section 14 - contract checks not covered by T-01..T-10
# ===========================================================================

def test_rules_run_reversed_range_returns_422(client):
    response = client.post("/api/rules/run", json={"from": "2026-06-02T00:00:00",
                                                  "to": "2026-06-01T00:00:00"})
    assert response.status_code == 422


def test_assets_list_health_ok_then_watch(client):
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 30, 10), [3.0])
    url = "/api/assets?as_of=2026-06-30T10:00:00"
    assert client.get(url).json[0]["health"] == "ok"
    with client.application.app_context():
        add_alert(status="open")
    assert client.get(url).json[0]["health"] == "watch"


def test_asset_readings_unknown_asset_404_and_response_fields(client):
    with client.application.app_context():
        seed()
        add_readings("S1", datetime(2026, 6, 1, 10), [3.2])
    window = "indicator=vibration_rms&from=2026-06-01T00:00:00&to=2026-06-02T00:00:00"
    assert client.get(f"/api/assets/missing/readings?{window}").status_code == 404
    rows = client.get(f"/api/assets/A1/readings?{window}").json
    assert len(rows) == 1
    assert {"reading_time", "value"} <= set(rows[0])
    assert rows[0]["value"] == 3.2


def test_alerts_status_filter_returns_only_matching_alerts(client):
    with client.application.app_context():
        seed()
        add_alert(status="open")
        add_alert(status="confirmed")
        add_alert(status="false_alarm")
    assert [a["status"] for a in client.get("/api/alerts?status=open").json] == ["open"]
    assert [a["status"] for a in client.get("/api/alerts?status=confirmed").json] == ["confirmed"]
    assert [a["status"] for a in client.get("/api/alerts?status=false_alarm").json] == ["false_alarm"]


def test_alerts_unknown_status_returns_400(client):
    assert client.get("/api/alerts?status=pending").status_code == 400


def test_false_alarm_422_without_reason_200_with_reason_then_409(client):
    with client.application.app_context():
        seed()
        alert_id = add_alert()
    url = f"/api/alerts/{alert_id}/false-alarm"
    assert client.post(url, json={}).status_code == 422
    assert client.post(url, json={"reason": ""}).status_code == 422
    ok = client.post(url, json={"reason": "Inspection found no fault"})
    assert ok.status_code == 200
    assert ok.json["status"] == "false_alarm"
    with client.application.app_context():
        alert = db.session.get(Alert, alert_id)
        assert alert.status == "false_alarm"
        assert alert.false_alarm_reason == "Inspection found no fault"
    # state machine: false_alarm is final
    assert client.post(url, json={"reason": "again"}).status_code == 409
    assert client.post(f"/api/alerts/{alert_id}/confirm").status_code == 409


# =========================================================================== SECTION 3
# Design decisions the TDD leaves open (record these in TDD section 21)
# ===========================================================================

def test_design_gap_in_readings_breaks_the_consecutive_run(client):
    """7.2 @10:00, 7.3 @10:10, 7.4 @10:30 (10:20 missing): the run is reset by the gap.

    The TDD counts consecutive valid readings and does not mention gaps; this
    implementation also requires the readings to be exactly 10 minutes apart.
    """
    with client.application.app_context():
        seed()
        start = datetime(2026, 6, 1, 10)
        for minute, value in [(0, 7.2), (10, 7.3), (30, 7.4)]:
            db.session.add(SensorReading(sensor_id="S1",
                                         reading_time=start + timedelta(minutes=minute), value=value))
        db.session.commit()
    assert client.post("/api/rules/run").json["alerts_created"] == 0
