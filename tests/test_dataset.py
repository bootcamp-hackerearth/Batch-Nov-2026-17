"""Checks on the real provided dataset in MySQL.

These tests skip themselves when the database is not reachable or the dataset is not loaded.
They delete all alerts and work orders before and after each test, so do not run them while you
are keeping demo data you need."""
from datetime import datetime

import pytest
from sqlalchemy import text

from app import create_app
from app.extensions import db
from app.models import Alert, Asset, FailureRecord, Sensor, SensorReading, Threshold

FULL_RUN = {"from": "2026-06-01T00:00:00", "to": "2026-06-30T10:00:00"}


@pytest.fixture()
def real():
    app = create_app({"TESTING": True})              # uses DATABASE_URL from .env
    with app.app_context():
        try:
            readings = SensorReading.query.count()
            Alert.query.count()
        except Exception as error:                   # no server, no tables, wrong password ...
            pytest.skip(f"MySQL dataset not available: {type(error).__name__}")
        if readings != 76245:
            pytest.skip("provided dataset not loaded (expected 76245 readings)")
        _clear()
        yield app.test_client()
        _clear()
        db.session.remove()


def _clear():
    db.session.rollback()
    db.session.execute(text("UPDATE alert SET work_order_id = NULL"))
    db.session.execute(text("DELETE FROM work_order"))
    db.session.execute(text("DELETE FROM alert"))
    db.session.commit()


def test_row_counts_match_the_dataset(real):
    assert (Asset.query.count(), Sensor.query.count(), Threshold.query.count(),
            FailureRecord.query.count(), SensorReading.query.count()) == (6, 18, 3, 5, 76245)


def test_full_run_finds_the_planted_problems(real):
    body = real.post("/api/rules/run", json=FULL_RUN).get_json()
    assert body["alerts_created"] == 3
    found = {(a.asset_id, a.indicator, a.alert_type): a for a in Alert.query.all()}

    threshold = found[("A-101", "vibration_rms", "threshold")]           # 7.4 to 7.8 from 12 June 08:00
    assert threshold.first_reading_time == datetime(2026, 6, 12, 8, 0)
    assert threshold.raised_at == datetime(2026, 6, 12, 8, 20)

    trend = found[("A-102", "vibration_rms", "trend")]                    # about 4.6 from 27 June 14:00
    assert trend.first_reading_time == datetime(2026, 6, 27, 13, 30)
    assert datetime(2026, 6, 27, 14, 0) <= trend.raised_at <= datetime(2026, 6, 27, 15, 0)

    assert ("A-201", "vibration_rms", "trend") in found                  # low baseline, hour mean above 1.3 x day mean


def test_invalid_readings_are_counted_and_not_used(real):
    assert real.post("/api/rules/run", json=FULL_RUN).get_json()["invalid_readings"] == 2   # -1 and NULL
    a203 = real.get("/api/assets/A-203/readings?indicator=vibration_rms&from=2026-06-18T11:50:00&to=2026-06-18T12:10:00").get_json()
    assert [r["reading_time"] for r in a203] == ["2026-06-18T11:50:00", "2026-06-18T12:10:00"]   # 12:00 (-1) is missing
    a201 = real.get("/api/assets/A-201/readings?indicator=temperature&from=2026-06-22T05:50:00&to=2026-06-22T06:10:00").get_json()
    assert [r["reading_time"] for r in a201] == ["2026-06-22T05:50:00", "2026-06-22T06:10:00"]   # 06:00 (NULL) is missing


def test_second_run_creates_nothing(real):
    real.post("/api/rules/run", json=FULL_RUN)
    assert real.post("/api/rules/run", json=FULL_RUN).get_json()["alerts_created"] == 0


def test_silent_sensor_and_asset_at_the_as_of_time(real):
    sensors = {s["sensor_id"]: s for s in real.get("/api/health/sensors").get_json()}
    assert sensors["S-A202-TMP"]["status"] == "silent"
    assert sensors["S-A202-TMP"]["last_reading_time"] == "2026-06-30T09:20:00"
    assert [s for s, v in sensors.items() if v["status"] == "silent"] == ["S-A202-TMP"]
    health = {a["asset_id"]: a["health"] for a in real.get("/api/assets").get_json()}
    assert health["A-202"] == "silent"


def test_assets_with_open_alerts_are_on_watch(real):
    real.post("/api/rules/run", json=FULL_RUN)
    health = {a["asset_id"]: a["health"] for a in real.get("/api/assets").get_json()}
    assert (health["A-101"], health["A-102"], health["A-201"]) == ("watch", "watch", "watch")
    assert health["A-103"] == "ok"


def test_detection_summary_matches_a_hand_count(real):
    real.post("/api/rules/run", json=FULL_RUN)
    # A-101 failed 14 June (alert 12 June) and A-102 failed 29 June (alert 27 June): detected.
    # A-201's alert (28 June) is after its failure (20 June). A-103 and A-202 have no alerts.
    assert real.get("/api/report/detection").get_json() == {"failures": 5, "detected": 2,
                                                            "alerts_per_asset_per_week": 0.12}


def test_confirming_the_a101_alert_creates_a_p1_work_order(real):
    real.post("/api/rules/run", json=FULL_RUN)
    alert = Alert.query.filter_by(asset_id="A-101").one()
    body = real.post(f"/api/alerts/{alert.alert_id}/confirm").get_json()
    assert body["priority"] == "P1"                                      # A-101 is criticality A
    assert real.post(f"/api/alerts/{alert.alert_id}/confirm").status_code == 409


# ---------------- asset CRUD on the real data ----------------
def _counts():
    return tuple(model.query.count() for model in (Asset, Sensor, SensorReading, Threshold, FailureRecord))


def test_crud_cycle_leaves_the_provided_data_unchanged(real):
    before = _counts()
    new = {"asset_id": "A-900", "name": "Demo pump", "asset_class": "II", "criticality": "B", "zone": "Zone 9"}
    assert real.post("/api/assets", json=new).status_code == 201
    assert real.get("/api/assets/A-900").get_json()["name"] == "Demo pump"
    assert real.patch("/api/assets/A-900", json={"name": "Demo pump v2"}).get_json()["name"] == "Demo pump v2"
    assert real.delete("/api/assets/A-900").status_code == 204
    assert _counts() == before == (6, 18, 76245, 3, 5)


def test_provided_assets_cannot_be_deleted_or_changed(real):
    before = _counts()
    for asset_id in ("A-101", "A-102", "A-202"):
        assert real.delete(f"/api/assets/{asset_id}").status_code == 409
        assert real.patch(f"/api/assets/{asset_id}", json={"name": "hacked"}).status_code == 409
    assert real.get("/api/assets/A-101").get_json()["protected"] is True
    assert real.get("/api/assets/A-101").get_json()["name"] != "hacked"
    assert _counts() == before
