"""Acceptance tests T-01 to T-10, using the values in the BRD and TDD."""
from datetime import datetime

from app import alerts
from app.extensions import db
from app.models import Alert, FailureRecord, WorkOrder
from tests.helpers import START, add_asset, add_readings, add_thresholds, end_of, run


def test_T01_threshold_alert(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [7.2, 7.2, 7.2]                                   # class II limit is 7.1
    add_readings("S-A-1-VIB", values)
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 1
    alert = Alert.query.one()
    assert (alert.alert_type, alert.indicator, alert.status) == ("threshold", "vibration_rms", "open")
    assert alert.first_reading_time == START                   # time of the first of the 3 readings


def test_T02_not_enough_readings(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [7.2, 7.2, 7.0]
    add_readings("S-A-1-VIB", values)
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 0
    assert Alert.query.count() == 0


def test_T03_no_duplicate_open_alert(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [7.2] * 6
    add_readings("S-A-1-VIB", values)
    first = run(client, START, end_of(values)).get_json()
    second = run(client, START, end_of(values)).get_json()
    assert (first["alerts_created"], second["alerts_created"]) == (1, 0)
    assert Alert.query.filter_by(asset_id="A-1", indicator="vibration_rms", status="open").count() == 1


def test_T04_invalid_reading_excluded(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [3.0, -1, 3.0]                                    # -1 is outside 0 to 100
    add_readings("S-A-1-VIB", values)
    body = run(client, START, end_of(values)).get_json()
    assert body["invalid_readings"] == 1
    readings = client.get("/api/assets/A-1/readings?indicator=vibration_rms").get_json()
    assert [r["value"] for r in readings] == [3.0, 3.0]        # the -1 is not used


def test_T05_trend_alert(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [10.0] * 144 + [14.0] * 6                         # day mean 10.0, hour mean 14.0 (> 13.0)
    add_readings("S-A-1-TMP", values)                          # temperature: all values far below 85
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 1
    alert = Alert.query.one()
    assert (alert.alert_type, alert.indicator) == ("trend", "temperature")


def test_T06_trend_not_triggered(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [10.0] * 144 + [12.0] * 6                         # hour mean 12.0 is below 13.0
    add_readings("S-A-1-TMP", values)
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 0


def test_T07_silent_sensor(app, client):
    add_thresholds(); add_asset("A-1", "II")
    app.config["AS_OF_TIME"] = datetime(2026, 6, 30, 10, 0)
    add_readings("S-A-1-VIB", [3.0], start=datetime(2026, 6, 30, 9, 25))     # 35 minutes before
    add_readings("S-A-1-TMP", [60.0], start=datetime(2026, 6, 30, 9, 30))    # exactly 30 minutes: not silent
    sensors = {s["sensor_id"]: s for s in client.get("/api/health/sensors").get_json()}
    assert sensors["S-A-1-VIB"]["status"] == "silent"
    assert sensors["S-A-1-TMP"]["status"] == "ok"
    assert sensors["S-A-1-CUR"]["status"] == "silent"                         # no reading at all


def test_T08_work_order_due_time(app, client):
    add_thresholds()
    expected = {"A": ("P1", datetime(2026, 7, 1, 10, 0)),      # 24 hours
                "B": ("P2", datetime(2026, 7, 3, 10, 0)),      # 72 hours
                "C": ("P3", datetime(2026, 7, 7, 10, 0))}      # 168 hours
    for number, criticality in enumerate("ABC", start=1):
        add_asset(f"A-{number}", "II", criticality)
        db.session.add(Alert(asset_id=f"A-{number}", indicator="vibration_rms", alert_type="threshold",
                             first_reading_time=START, raised_at=START, status="open"))
    db.session.commit()
    for alert in Alert.query.order_by(Alert.alert_id).all():
        work_order = alerts.confirm_alert(alert.alert_id, now=datetime(2026, 6, 30, 10, 0))
        criticality = alert.asset_id[-1]
        letter = "ABC"[int(criticality) - 1]
        assert (work_order.priority, work_order.due_by) == expected[letter]


def test_T09_no_second_work_order(app, client):
    add_thresholds(); add_asset("A-1", "II", "A")
    db.session.add(Alert(asset_id="A-1", indicator="vibration_rms", alert_type="threshold",
                         first_reading_time=START, raised_at=START, status="open"))
    db.session.commit()
    alert_id = Alert.query.one().alert_id
    first = client.post(f"/api/alerts/{alert_id}/confirm")
    second = client.post(f"/api/alerts/{alert_id}/confirm")
    assert first.status_code == 201
    assert first.get_json()["priority"] == "P1"
    assert second.status_code == 409
    assert WorkOrder.query.count() == 1


def test_T10_detection_summary(app, client):
    add_thresholds(); add_asset("A-1", "II"); add_asset("A-2", "II")
    db.session.add(Alert(asset_id="A-1", indicator="vibration_rms", alert_type="threshold",
                         first_reading_time=datetime(2026, 6, 10, 8, 0), raised_at=datetime(2026, 6, 10, 8, 20),
                         status="open"))
    db.session.add_all([FailureRecord(asset_id="A-1", failed_at=datetime(2026, 6, 20, 16, 0), failure_mode="bearing"),
                        FailureRecord(asset_id="A-2", failed_at=datetime(2026, 6, 22, 9, 0), failure_mode="imbalance")])
    db.session.commit()
    add_readings("S-A-1-VIB", [1.0], start=datetime(2026, 6, 1))
    add_readings("S-A-1-VIB", [1.0], start=datetime(2026, 6, 14))                 # 14 days of data = 2 weeks
    body = client.get("/api/report/detection").get_json()
    assert (body["detected"], body["failures"]) == (1, 2)
    assert body["alerts_per_asset_per_week"] == round(1 / (2 * (14 / 7)), 2)
