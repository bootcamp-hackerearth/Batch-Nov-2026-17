from datetime import datetime, timedelta
import pytest

from app.extensions import db
from app.models import Asset, Sensor, SensorReading, Threshold, Alert, FailureRecord, WorkOrder


def seed_base():
    db.session.add(Asset(
        asset_id="A1", name="Test Pump", asset_class="II",
        criticality="A", zone="Z1"
    ))
    db.session.add(Sensor(
        sensor_id="S1", asset_id="A1", indicator="vibration_rms", unit="mm/s"
    ))
    db.session.add(Threshold(
        indicator="vibration_rms", asset_class="II", limit_value=7.1
    ))
    db.session.commit()


def test_t01_readings_query_returns_valid_rows(client):
    with client.application.app_context():
        seed_base()
        now = datetime(2026, 6, 1, 10, 0)
        db.session.add(SensorReading(sensor_id="S1", reading_time=now, value=3.2))
        db.session.commit()
    response = client.get(
        "/api/assets/A1/readings?indicator=vibration_rms&start=2026-06-01T00:00:00&end=2026-06-02T00:00:00"
    )
    assert response.status_code == 200
    assert len(response.json) == 1


def test_t02_three_consecutive_threshold_readings_create_alert(client):
    with client.application.app_context():
        seed_base()
        start = datetime(2026, 6, 1, 10)
        for i, value in enumerate([7.2, 7.3, 7.4]):
            db.session.add(SensorReading(
                sensor_id="S1", reading_time=start + timedelta(minutes=10*i),
                value=value
            ))
        db.session.commit()
    result = client.post("/api/rules/run")
    assert result.status_code == 200
    assert result.json["created_alerts"] == 1


def test_t03_trend_rule_uses_six_and_144_readings(client):
    with client.application.app_context():
        seed_base()
        start = datetime(2026, 6, 1)
        for i in range(144):
            db.session.add(SensorReading(
                sensor_id="S1", reading_time=start + timedelta(minutes=10*i),
                value=3
            ))
        for i in range(6):
            db.session.add(SensorReading(
                sensor_id="S1",
                reading_time=start + timedelta(minutes=10*(144+i)), value=4.2
            ))
        db.session.commit()
    result = client.post("/api/rules/run")
    assert result.json["created_alerts"] == 1
    with client.application.app_context():
        assert Alert.query.first().alert_type == "trend"


def test_t04_repeated_rule_run_does_not_duplicate_open_alert(client):
    with client.application.app_context():
        seed_base()
        start = datetime(2026, 6, 1, 10)
        for i, value in enumerate([7.2, 7.3, 7.4]):
            db.session.add(SensorReading(
                sensor_id="S1", reading_time=start + timedelta(minutes=10*i),
                value=value
            ))
        db.session.commit()
    assert client.post("/api/rules/run").json["created_alerts"] == 1
    assert client.post("/api/rules/run").json["created_alerts"] == 0


def test_t05_invalid_null_and_out_of_range_readings_are_counted(client):
    with client.application.app_context():
        seed_base()
        db.session.add_all([
            SensorReading(sensor_id="S1", reading_time=datetime(2026, 6, 1), value=-1),
            SensorReading(sensor_id="S1", reading_time=datetime(2026, 6, 1, 0, 10), value=None),
        ])
        db.session.commit()
    result = client.post("/api/rules/run")
    assert result.status_code == 200
    assert result.json["invalid_readings"] == 2


def test_t06_sensor_is_silent_after_thirty_minutes(client):
    with client.application.app_context():
        seed_base()
        db.session.add(SensorReading(
            sensor_id="S1", reading_time=datetime(2026, 6, 1, 9, 25), value=3.0
        ))
        db.session.commit()
    response = client.get("/api/health/sensors?as_of=2026-06-01T10:00:00")
    assert response.json["sensors"][0]["status"] == "silent"
    assert response.json["assets"][0]["health"] == "silent"


def test_t07_confirm_creates_one_work_order_with_criticality_due_date(client):
    with client.application.app_context():
        seed_base()
        now = datetime(2026, 6, 1, 10)
        alert = Alert(
            asset_id="A1", indicator="vibration_rms", alert_type="threshold",
            first_reading_time=now, raised_at=now
        )
        db.session.add(alert)
        db.session.commit()
        alert_id = alert.alert_id
    response = client.post(f"/api/alerts/{alert_id}/confirm")
    assert response.status_code == 201
    assert response.json["priority"] == "P1"
    assert response.json["due_by"]


def test_t08_false_alarm_requires_a_reason(client):
    with client.application.app_context():
        seed_base()
        now = datetime(2026, 6, 1)
        alert = Alert(
            asset_id="A1", indicator="vibration_rms", alert_type="threshold",
            first_reading_time=now, raised_at=now
        )
        db.session.add(alert)
        db.session.commit()
        alert_id = alert.alert_id
    assert client.post(f"/api/alerts/{alert_id}/false-alarm", json={}).status_code == 422
    assert client.post(
        f"/api/alerts/{alert_id}/false-alarm",
        json={"reason": "Inspection found no fault"}
    ).status_code == 200


def test_t09_invalid_dates_unknown_assets_and_second_confirm_errors(client):
    with client.application.app_context():
        seed_base()
        now = datetime(2026, 6, 1)
        alert = Alert(
            asset_id="A1", indicator="vibration_rms", alert_type="threshold",
            first_reading_time=now, raised_at=now
        )
        db.session.add(alert)
        db.session.commit()
        alert_id = alert.alert_id
    assert client.get("/api/assets/missing/readings?start=2026-06-01&end=2026-06-02").status_code == 404
    assert client.get("/api/assets/A1/readings?start=bad&end=2026-06-02").status_code == 400
    assert client.get("/api/assets/A1/readings?indicator=bad&start=2026-06-01&end=2026-06-02").status_code == 400
    assert client.post(f"/api/alerts/{alert_id}/confirm").status_code == 201
    assert client.post(f"/api/alerts/{alert_id}/confirm").status_code == 409


def test_t10_detection_report_counts_alerts_in_fourteen_day_window(client):
    with client.application.app_context():
        seed_base()
        failed = datetime(2026, 6, 20, 10)
        db.session.add(Asset(asset_id="A2", name="Second asset", asset_class="I", criticality="B"))
        db.session.add_all([
            FailureRecord(asset_id="A1", failed_at=failed, failure_mode="bearing"),
            FailureRecord(asset_id="A2", failed_at=failed + timedelta(days=1), failure_mode="motor"),
        ])
        db.session.add(Alert(
            asset_id="A1", indicator="vibration_rms", alert_type="threshold",
            first_reading_time=failed-timedelta(days=10),
            raised_at=failed-timedelta(days=10)
        ))
        db.session.commit()
    report = client.get("/api/report/detection")
    assert report.status_code == 200
    assert report.json["detected"] == 1
    assert report.json["failures"] == 2



def test_cors_preflight_is_enabled(client):
    response = client.options(
        "/api/assets",
        headers={"Origin": "http://localhost:3000",
                 "Access-Control-Request-Method": "GET"}
    )
    assert response.status_code in (200, 204)
    assert "Access-Control-Allow-Origin" in response.headers


def test_rule_run_reversed_range_returns_422(client):
    response = client.post("/api/rules/run", json={"from": "2026-06-02T00:00:00", "to": "2026-06-01T00:00:00"})
    assert response.status_code == 422


def test_asset_list_includes_health(client):
    with client.application.app_context():
        seed_base()
        db.session.add(SensorReading(sensor_id="S1", reading_time=datetime(2026, 6, 30, 10), value=3.0))
        db.session.commit()
    response = client.get("/api/assets?as_of=2026-06-30T10:00:00")
    assert response.status_code == 200
    assert response.json[0]["health"] == "ok"


def test_alert_list_rejects_unknown_status(client):
    response = client.get("/api/alerts?status=pending")
    assert response.status_code == 400


def test_work_order_due_hours_and_priority_mapping(client):
    with client.application.app_context():
        seed_base()
        now = datetime(2026, 6, 1, 10)
        alert = Alert(asset_id="A1", indicator="vibration_rms", alert_type="threshold", first_reading_time=now, raised_at=now)
        db.session.add(alert); db.session.commit(); alert_id = alert.alert_id
    result = client.post(f"/api/alerts/{alert_id}/confirm")
    assert result.status_code == 201
    assert result.json["priority"] == "P1"
    with client.application.app_context():
        assert WorkOrder.query.filter_by(alert_id=alert_id).count() == 1
        assert Alert.query.get(alert_id).work_order_id is not None


def test_supplemental_reading_crud_endpoints(client):
    with client.application.app_context():
        seed_base()
    created = client.post("/api/readings", json={
        "sensor_id": "S1", "reading_time": "2026-07-01T00:00:00", "value": 3.4
    })
    assert created.status_code == 201
    reading_id = created.json["reading_id"]
    assert client.get(f"/api/readings/{reading_id}").status_code == 200
    updated = client.put(f"/api/readings/{reading_id}", json={"value": 3.8})
    assert updated.status_code == 200 and updated.json["value"] == 3.8
    assert client.get("/api/readings?sensor_id=S1&limit=10").status_code == 200
    assert client.delete(f"/api/readings/{reading_id}").status_code == 204
    assert client.get(f"/api/readings/{reading_id}").status_code == 404


def test_supplemental_reading_crud_validates_sensor_and_physical_range(client):
    with client.application.app_context():
        seed_base()
    assert client.post("/api/readings", json={
        "sensor_id": "missing", "reading_time": "2026-07-01T00:00:00", "value": 3.4
    }).status_code == 404
    assert client.post("/api/readings", json={
        "sensor_id": "S1", "reading_time": "2026-07-01T00:00:00", "value": -1
    }).status_code == 422


def test_t02_two_high_readings_then_normal_does_not_alert(client):
    with client.application.app_context():
        seed_base()
        start = datetime(2026, 6, 1, 10)
        for i, value in enumerate([7.2, 7.3, 7.0]):
            db.session.add(SensorReading(sensor_id="S1", reading_time=start + timedelta(minutes=10 * i), value=value))
        db.session.commit()
    response = client.post("/api/rules/run")
    assert response.status_code == 200
    assert response.json["alerts_created"] == 0


def test_t02_gap_between_high_readings_breaks_consecutive_run(client):
    with client.application.app_context():
        seed_base()
        start = datetime(2026, 6, 1, 10)
        for minute, value in [(0, 7.2), (10, 7.3), (30, 7.4)]:
            db.session.add(SensorReading(sensor_id="S1", reading_time=start + timedelta(minutes=minute), value=value))
        db.session.commit()
    assert client.post("/api/rules/run").json["alerts_created"] == 0


def test_t06_trend_does_not_trigger_at_or_below_1_3_ratio(client):
    with client.application.app_context():
        seed_base()
        start = datetime(2026, 6, 1)
        values = [3.0] * 144 + [3.9] * 6
        for i, value in enumerate(values):
            db.session.add(SensorReading(sensor_id="S1", reading_time=start + timedelta(minutes=10 * i), value=value))
        db.session.commit()
    assert client.post("/api/rules/run").json["alerts_created"] == 0


@pytest.mark.parametrize("criticality, expected_priority, expected_hours", [
    ("A", "P1", 24), ("B", "P2", 72), ("C", "P3", 168),
])
def test_work_order_due_time_for_each_criticality(client, criticality, expected_priority, expected_hours):
    with client.application.app_context():
        db.session.add(Asset(asset_id="ASSET-" + criticality, name="Test", asset_class="II", criticality=criticality))
        db.session.commit()
        now = datetime(2026, 6, 1, 10)
        alert = Alert(asset_id="ASSET-" + criticality, indicator="vibration_rms", alert_type="threshold", first_reading_time=now, raised_at=now)
        db.session.add(alert); db.session.commit(); alert_id = alert.alert_id
    response = client.post(f"/api/alerts/{alert_id}/confirm")
    assert response.status_code == 201
    assert response.json["priority"] == expected_priority
    with client.application.app_context():
        order = WorkOrder.query.filter_by(alert_id=alert_id).one()
        assert (order.due_by - order.created_at).total_seconds() == expected_hours * 3600
