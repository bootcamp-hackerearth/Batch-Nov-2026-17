from datetime import timedelta
from sqlalchemy import inspect
from app.models import db, Sensor
from flask import current_app
from app.data import read_rows
from conftest import BASE

READINGS = (
    "/api/assets/A/readings?indicator=vibration_rms"
    "&from=2026-06-01T00:00:00&to=2026-06-02T00:00:00"
)


def test_schema(client):
    assert set(inspect(db.engine).get_table_names()) == {
        "asset",
        "sensor",
        "sensor_reading",
        "threshold",
        "failure_record",
        "alert",
        "work_order",
    }
    assert {"sensor_id", "reading_time"} in [
        set(c["column_names"])
        for c in inspect(db.engine).get_unique_constraints("sensor_reading")
    ]
    assert {"alert_id"} in [
        set(c["column_names"])
        for c in inspect(db.engine).get_unique_constraints("work_order")
    ]


def test_t04_readings(client):
    rows, bad = read_rows("A", "vibration_rms", BASE, BASE + timedelta(days=1))
    assert len(rows) == 3 and bad == 1
    response = client.get(READINGS)
    assert (
        response.status_code == 200 and [r["value"] for r in response.json] == [7.2] * 3
    )


def test_t07_health(client):
    assert client.get("/api/assets").json == [{"asset_id": "A", "health": "ok"}]
    assert client.get("/api/health/sensors").json == [
        {"sensor_id": "S", "last_reading_time": "2026-06-01 00:30:00", "status": "ok"}
    ]
    db.session.add(
        Sensor(sensor_id="EMPTY", asset_id="A", indicator="temperature", unit="deg C")
    )
    db.session.commit()
    assert client.get("/api/assets").json == [{"asset_id": "A", "health": "silent"}]
    assert client.get("/api/health/sensors").json[0]["status"] == "silent"


def test_read_errors(client):
    for path, status in [
        ("/api/assets/unknown/readings", 404),
        ("/api/assets/A/readings?indicator=x", 400),
        ("/api/assets/A/readings?indicator=vibration_rms", 400),
        ("/does-not-exist", 404),
    ]:
        r = client.get(path)
        assert r.status_code == status and set(r.json["error"]) == {"message", "field"}


def test_cors(client):
    assert (
        client.get(
            "/api/assets", headers={"Origin": "http://localhost:5001"}
        ).headers.get("Access-Control-Allow-Origin")
        == "http://localhost:5001"
    )
    assert (
        "Access-Control-Allow-Origin"
        not in client.get(
            "/api/assets", headers={"Origin": "https://untrusted.invalid"}
        ).headers
    )


def test_public_api_contract(client):
    expected = {
        ("POST", "/api/rules/run"),
        ("GET", "/api/assets"),
        ("GET", "/api/assets/<asset_id>/readings"),
        ("GET", "/api/alerts"),
        ("POST", "/api/alerts/<int:alert_id>/confirm"),
        ("POST", "/api/alerts/<int:alert_id>/false-alarm"),
        ("GET", "/api/health/sensors"),
        ("GET", "/api/report/detection"),
    }
    actual = {
        (method, rule.rule)
        for rule in current_app.url_map.iter_rules()
        if rule.rule.startswith("/api/")
        for method in rule.methods - {"HEAD", "OPTIONS"}
    }
    supplemental = {
        ("POST", "/api/assets"),
        ("GET", "/api/assets/<asset_id>"),
        ("PUT", "/api/assets/<asset_id>"),
        ("DELETE", "/api/assets/<asset_id>"),
        ("GET", "/api/sensors"),
        ("POST", "/api/sensors"),
        ("GET", "/api/sensors/<sensor_id>"),
        ("PUT", "/api/sensors/<sensor_id>"),
        ("DELETE", "/api/sensors/<sensor_id>"),
        ("GET", "/api/readings"),
        ("POST", "/api/readings"),
        ("GET", "/api/readings/<int:reading_id>"),
        ("PUT", "/api/readings/<int:reading_id>"),
        ("DELETE", "/api/readings/<int:reading_id>"),
    }
    assert actual == expected | supplemental
