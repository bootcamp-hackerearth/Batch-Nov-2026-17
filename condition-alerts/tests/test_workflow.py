from datetime import datetime, timedelta, timezone
import logging
import pytest
from app.models import db, Alert, WorkOrder, SensorReading, Sensor, Threshold
from app.alerts import confirm
from conftest import BASE


def run(client, start="2026-06-01 00:00:00", end="2026-06-30 10:00:00"):
    return client.post("/api/rules/run", json={"from": start, "to": end})


def get_alert(client):
    return client.get("/api/alerts").json[0]


def replace_readings(values, indicator="vibration_rms"):
    db.session.query(SensorReading).delete()
    sensor = db.session.get(Sensor, "S")
    sensor.indicator = indicator
    db.session.flush()
    for i, v in enumerate(values):
        db.session.add(
            SensorReading(
                sensor_id="S", reading_time=BASE + timedelta(minutes=i * 10), value=v
            )
        )
    db.session.commit()


def test_t01_t03_t04_and_logging(client, caplog):
    with caplog.at_level(logging.INFO):
        assert run(client).json == {"alerts_created": 1, "invalid_readings": 1}
    assert "readings=4 invalid=1 alerts=1" in caplog.text
    assert run(client).json == {"alerts_created": 0, "invalid_readings": 1}
    a = get_alert(client)
    assert (a["alert_type"], a["first_reading_time"], a["raised_at"]) == (
        "threshold",
        "2026-06-01 00:00:00",
        "2026-06-01 00:20:00",
    )
    assert client.get("/api/assets").json == [{"asset_id": "A", "health": "watch"}]


def test_t02(client):
    replace_readings([7.2, 7.2, 7.0])
    assert run(client).json["alerts_created"] == 0


@pytest.mark.parametrize("recent,expected", [(14, 1), (12, 0), (13, 0)])
def test_t05_t06(client, recent, expected):
    replace_readings([10] * 144 + [recent] * 6, "current")
    assert run(client).json["alerts_created"] == expected
    if expected:
        assert get_alert(client)["alert_type"] == "trend"


def test_t08_and_t09(client):
    run(client)
    aid = get_alert(client)["alert_id"]
    before = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    response = client.post(f"/api/alerts/{aid}/confirm")
    assert response.status_code == 201 and response.json["priority"] == "P1"
    order = db.session.get(WorkOrder, response.json["work_order_id"])
    assert order.alert.alert_id == aid and order.asset.asset_id == "A"
    assert order.created_at >= before and order.due_by - order.created_at == timedelta(
        hours=24
    )
    assert datetime.fromisoformat(response.json["due_by"]) == order.due_by
    alert = db.session.get(Alert, aid)
    assert alert.status == "confirmed" and alert.work_order_id == order.work_order_id
    assert client.post(f"/api/alerts/{aid}/confirm").status_code == 409
    assert db.session.query(WorkOrder).count() == 1
    assert run(client).json["alerts_created"] == 0


def test_t08_exact_time(client):
    run(client)
    now = datetime(2026, 6, 30, 10)
    result = confirm(get_alert(client)["alert_id"], now)
    assert result["priority"] == "P1" and result["due_by"] == datetime(2026, 7, 1, 10)


def test_review_and_overlap_then_new_problem(client):
    replace_readings([8, 8, 8, 8, 2, 8, 8, 8])
    assert run(client, end="2026-06-01 00:30:00").json["alerts_created"] == 1
    aid = get_alert(client)["alert_id"]
    path = f"/api/alerts/{aid}/false-alarm"
    assert client.post(path, json={"reason": " "}).status_code == 422
    assert client.post(path, json={"reason": "Inspection normal"}).json == {
        "status": "false_alarm"
    }
    assert client.post(path, json={"reason": "again"}).status_code == 409
    assert client.post(f"/api/alerts/{aid}/confirm").status_code == 409
    assert db.session.query(WorkOrder).count() == 0
    assert (
        run(client, start="2026-06-01 00:10:00", end="2026-06-01 00:30:00").json[
            "alerts_created"
        ]
        == 0
    )
    assert run(client).json["alerts_created"] == 1
    assert get_alert(client)["first_reading_time"] == "2026-06-01 00:50:00"
    assert (
        client.get("/api/alerts?status=false_alarm").json[0]["false_alarm_reason"]
        == "Inspection normal"
    )


def test_invalid_breaks_threshold(client):
    replace_readings([8, -1, 8, 8])
    assert run(client).json == {"alerts_created": 0, "invalid_readings": 1}


def test_threshold_table_authority(client):
    db.session.get(Threshold, ("vibration_rms", "II")).limit_value = 8
    db.session.commit()
    assert run(client).json["alerts_created"] == 0


def test_errors(client):
    for response, status in [
        (client.get("/api/alerts?status=x"), 400),
        (client.post("/api/rules/run", json={}), 400),
        (run(client, start="2026-07-01 00:00:00"), 422),
        (client.post("/api/alerts/999/confirm"), 404),
        (client.post("/api/alerts/999/false-alarm", json={"reason": "valid"}), 404),
        (client.post("/api/alerts/999/false-alarm", json={"reason": "x" * 201}), 422),
    ]:
        assert response.status_code == status and set(response.json["error"]) == {
            "message",
            "field",
        }


def test_atomic_rollback(client, monkeypatch):
    run(client)
    aid = get_alert(client)["alert_id"]

    def broken_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", broken_commit)
    response = client.post(f"/api/alerts/{aid}/confirm")
    assert response.status_code == 500 and set(response.json["error"]) == {
        "message",
        "field",
    }
    assert db.session.query(WorkOrder).count() == 0
    assert db.session.get(Alert, aid).status == "open"


def test_r05_second_episode_blocked_while_alert_open(client):
    replace_readings([8, 8, 8, 2, 8, 8, 8])
    assert run(client, end="2026-06-01 00:20:00").json["alerts_created"] == 1
    first = get_alert(client)
    assert run(client).json["alerts_created"] == 0
    assert client.get("/api/alerts").json == [first]
    assert db.session.query(Alert).count() == 1


def test_r04_silent_takes_precedence_over_watch(client):
    assert run(client).json["alerts_created"] == 1
    assert client.get("/api/assets").json == [{"asset_id": "A", "health": "watch"}]
    db.session.add(
        Sensor(sensor_id="EMPTY", asset_id="A", indicator="temperature", unit="deg C")
    )
    db.session.commit()
    assert client.get("/api/assets").json == [{"asset_id": "A", "health": "silent"}]
    assert get_alert(client)["status"] == "open"
