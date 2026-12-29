"""The additional CRUD must not modify the official data or rule engine."""

import re
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import select

from app import create_app
from app.models import (
    Alert,
    Asset,
    FailureRecord,
    Sensor,
    SensorReading,
    Threshold,
    WorkOrder,
    db,
)

MODELS = (Asset, Sensor, SensorReading, Threshold, FailureRecord, Alert, WorkOrder)
START = datetime(2026, 7, 1)


def snapshot():
    """Exact rows, not just counts, including maintenance history."""
    return {
        model.__tablename__: db.session.execute(
            select(model.__table__).order_by(*model.__table__.primary_key.columns)
        ).all()
        for model in MODELS
    }


def asset(client, asset_id="DEMO-TEST"):
    result = client.post(
        "/api/assets",
        json={
            "asset_id": asset_id,
            "name": "Demo Pump",
            "asset_class": "II",
            "criticality": "A",
        },
    )
    assert result.status_code == 201, result.json
    return result.json["asset_id"]


def sensor(client, aid, indicator="vibration_rms"):
    result = client.post("/api/sensors", json={"asset_id": aid, "indicator": indicator})
    assert result.status_code == 201, result.json
    return result.json["sensor_id"]


def reading(client, sid, stamp=START, value=2):
    result = client.post(
        "/api/readings",
        json={"sensor_id": sid, "reading_time": stamp.isoformat(), "value": value},
    )
    assert result.status_code == 201, result.json
    return result.json["reading_id"]


def batch(client, sid, values, start=START):
    return client.post(
        "/api/readings",
        json={
            "sensor_id": sid,
            "readings": [
                {
                    "reading_time": (start + timedelta(minutes=i * 10)).isoformat(),
                    "value": value,
                }
                for i, value in enumerate(values)
            ],
        },
    )


def run_demo(client):
    return client.post(
        "/api/rules/run",
        json={
            "from": START.isoformat(),
            "to": (START + timedelta(minutes=1490)).isoformat(),
        },
    )


def test_crud_lifecycle(client):
    before = snapshot()
    aid = asset(client)
    assert client.get(f"/api/assets/{aid}").json["name"] == "Demo Pump"
    assert (
        client.put(
            f"/api/assets/{aid}", json={"name": "Demo Motor", "zone": "Demo"}
        ).json["name"]
        == "Demo Motor"
    )
    sid = sensor(client, aid)
    assert client.get(f"/api/sensors?asset_id={aid}").json[0]["sensor_id"] == sid
    result = client.put(f"/api/sensors/{sid}", json={"indicator": "temperature"})
    assert result.status_code == 200 and result.json["unit"] == "deg C"
    assert client.get(f"/api/sensors/{sid}").json["indicator"] == "temperature"
    rid = reading(client, sid, value=70)
    assert client.get(f"/api/readings/{rid}").json["value"] == 70
    assert client.put(f"/api/readings/{rid}", json={"value": 71}).json["value"] == 71
    assert client.get(f"/api/readings?sensor_id={sid}").json[0]["value"] == 71
    assert client.delete(f"/api/readings/{rid}").status_code == 204
    assert client.get(f"/api/readings/{rid}").status_code == 404
    reading(client, sid, value=75)
    assert client.delete(f"/api/sensors/{sid}").json["deleted"] == {
        "sensors": 1,
        "readings": 1,
    }
    assert client.get(f"/api/sensors/{sid}").status_code == 404
    assert client.delete(f"/api/assets/{aid}").status_code == 200
    assert client.get(f"/api/assets/{aid}").status_code == 404
    assert snapshot() == before


def test_official_data_protected(client):
    before = snapshot()
    rid = db.session.scalar(
        select(SensorReading.reading_id).where(SensorReading.sensor_id == "S")
    )
    for method, path, payload in [
        (
            "POST",
            "/api/assets",
            {"asset_id": "A", "name": "X", "asset_class": "I", "criticality": "A"},
        ),
        ("PUT", "/api/assets/A", {"name": "changed"}),
        ("DELETE", "/api/assets/A", None),
        ("POST", "/api/sensors", {"asset_id": "A", "indicator": "current"}),
        ("PUT", "/api/sensors/S", {"indicator": "temperature"}),
        ("DELETE", "/api/sensors/S", None),
        (
            "POST",
            "/api/readings",
            {"sensor_id": "S", "reading_time": START.isoformat(), "value": 1},
        ),
        ("PUT", f"/api/readings/{rid}", {"value": 1}),
        ("DELETE", f"/api/readings/{rid}", None),
    ]:
        r = client.open(path, method=method, json=payload)
        assert r.status_code == (422 if path == "/api/assets" else 403), (path, r.json)
    assert snapshot() == before


def test_validation_and_atomic_batch(client):
    aid = asset(client)
    assert (
        client.post(
            "/api/assets",
            json={
                "asset_id": aid,
                "name": "Duplicate",
                "asset_class": "II",
                "criticality": "A",
            },
        ).status_code
        == 409
    )
    assert client.put(f"/api/assets/{aid}", json={"name": "x" * 101}).status_code == 422
    sid = sensor(client, aid)
    assert (
        client.post(
            "/api/sensors", json={"asset_id": aid, "indicator": "vibration_rms"}
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/sensors",
            json={"asset_id": aid, "indicator": "current", "unit": "mm/s"},
        ).status_code
        == 422
    )
    for value in [-1, 101, True, None, 1.2345, "5"]:
        response = client.post(
            "/api/readings",
            json={"sensor_id": sid, "reading_time": START.isoformat(), "value": value},
        )
        assert response.status_code == 422
    assert (
        client.post(
            "/api/readings",
            json={"sensor_id": sid, "reading_time": "2026-07-01T00:03:00", "value": 2},
        ).status_code
        == 422
    )
    reading(client, sid)
    assert batch(client, sid, [3, 4]).status_code == 409
    assert len(client.get(f"/api/readings?sensor_id={sid}").json) == 1
    assert (
        batch(client, sid, [3, 101], START + timedelta(minutes=10)).status_code == 422
    )
    assert len(client.get(f"/api/readings?sensor_id={sid}").json) == 1
    assert (
        client.put(f"/api/sensors/{sid}", json={"indicator": "current"}).status_code
        == 409
    )
    assert client.put(f"/api/sensors/{sid}", json={"asset_id": "A"}).status_code == 400


def test_demo_alerts_and_cleanup_on_full_official_dataset():
    """Load the exact official INSERT data and retain even preexisting alerts/orders."""
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        db.create_all()
        raw = (Path(__file__).parents[1] / "sql/dataset.sql").read_text()
        with db.engine.begin() as conn:
            for stmt in re.findall(r"INSERT INTO .*?;", raw, re.DOTALL):
                stmt = re.sub(
                    r"'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})'", r"'\1.000000'", stmt
                )
                conn.exec_driver_sql(stmt)
        client = app.test_client()
        verify_official_demo(client)
        db.session.remove()
        db.engine.dispose()


def verify_official_demo(client):
    """Shared integration scenario, also executed on opt-in MySQL."""
    assert (
        client.post(
            "/api/rules/run",
            json={"from": "2026-06-01T00:00:00", "to": "2026-06-30T10:00:00"},
        ).json["alerts_created"]
        == 3
    )
    original_alert = next(
        a for a in client.get("/api/alerts").json if a["asset_id"] == "A-101"
    )
    assert (
        client.post(f"/api/alerts/{original_alert['alert_id']}/confirm").status_code
        == 201
    )
    before = snapshot()
    aid = asset(client)
    vib = sensor(client, aid, "vibration_rms")
    tmp = sensor(client, aid, "temperature")
    cur = sensor(client, aid, "current")
    assert batch(client, vib, [8] * 3).status_code == 201
    assert batch(client, tmp, [90] * 3).status_code == 201
    assert batch(client, cur, [10] * 144 + [14] * 6).status_code == 201
    assert db.session.query(Alert).filter_by(asset_id=aid).count() == 0
    assert run_demo(client).json == {"alerts_created": 3, "invalid_readings": 0}
    assert run_demo(client).json == {"alerts_created": 0, "invalid_readings": 0}
    alerts = {
        a["indicator"]: a
        for a in client.get("/api/alerts").json
        if a["asset_id"] == aid
    }
    assert {k: a["alert_type"] for k, a in alerts.items()} == {
        "current": "trend",
        "temperature": "threshold",
        "vibration_rms": "threshold",
    }
    rid = client.get(f"/api/readings?sensor_id={vib}").json[0]["reading_id"]
    assert client.put(f"/api/readings/{rid}", json={"value": 2}).status_code == 409
    assert client.delete(f"/api/sensors/{vib}").status_code == 409
    assert (
        client.post(
            f"/api/alerts/{alerts['vibration_rms']['alert_id']}/confirm"
        ).status_code
        == 201
    )
    assert (
        client.post(
            f"/api/alerts/{alerts['temperature']['alert_id']}/false-alarm",
            json={"reason": "Demo"},
        ).status_code
        == 200
    )
    result = client.delete(f"/api/assets/{aid}")
    assert result.status_code == 200, result.json
    assert result.json["deleted"] == {
        "assets": 1,
        "sensors": 3,
        "readings": 156,
        "alerts": 3,
        "work_orders": 1,
    }
    assert snapshot() == before


def test_cleanup_rollback(client, monkeypatch):
    aid = asset(client)
    sid = sensor(client, aid)
    reading(client, sid)
    before = snapshot()

    def fail():
        raise RuntimeError("simulated transaction failure")

    monkeypatch.setattr(db.session, "commit", fail)
    assert client.delete(f"/api/assets/{aid}").status_code == 500
    assert snapshot() == before


@pytest.mark.parametrize("method", ["POST", "PUT", "DELETE"])
def test_demo_cors(client, method):
    headers = {
        "Origin": "http://localhost:5001",
        "Access-Control-Request-Method": method,
    }
    path = "/api/assets" if method == "POST" else "/api/assets/DEMO-TEST"
    response = client.options(path, headers=headers)
    assert response.headers["Access-Control-Allow-Origin"] == headers["Origin"]
    assert method in response.headers["Access-Control-Allow-Methods"]
    headers["Origin"] = "https://untrusted.invalid"
    assert (
        "Access-Control-Allow-Origin"
        not in client.options(path, headers=headers).headers
    )
