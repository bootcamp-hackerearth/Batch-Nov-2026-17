"""Acceptance tests T-01 to T-08 from MFG-CP-05 Technical Design, section 17."""
from datetime import datetime, timedelta
from math import sin, tau

import pytest
import main
import storage
from config import DATA_FILES
from models.entities import Reading, WindowFeature
from ingest.readings import ingest_readings
from features.windows import calculate_window_features
from budget.false_alarms import threshold_for_asset
from evaluation.metrics import evaluate_alerts
from detection.health import check_sensor_health

NOW = datetime(2026, 1, 10, 10)
ASSET = {"asset_id": "A1", "name": "Motor", "class": "II", "criticality": "A"}


@pytest.fixture(autouse=True)
def isolated_data(monkeypatch, tmp_path):
    # Use temporary JSON files, never the project's real data.
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(storage, "DATA_FILES", {k: tmp_path / p.name for k, p in DATA_FILES.items()})
    monkeypatch.setattr(main, "_now", lambda: NOW)
    storage.save_records("assets", [ASSET])


def analyse_windows(monkeypatch, values):
    # Supply already calculated windows to test detection independently.
    windows = [WindowFeature("A1", (NOW + timedelta(minutes=10*i)).isoformat(),
                             v, v, 0, 40, 0, 2) for i, v in enumerate(values)]
    monkeypatch.setattr(main, "_asset_windows", lambda asset: windows)
    main.analyse_assets()
    return [a for a in storage.load_records("alerts")
            if a["type"] == "threshold" and a["indicator"] == "vibration_rms"]


def test_t01_threshold(monkeypatch):
    alerts = analyse_windows(monkeypatch, [7.2, 7.2, 7.2])
    assert len(alerts) == 1
    assert alerts[0]["asset_id"] == "A1"
    assert alerts[0]["status"] == "new"


def test_t02_persistence(monkeypatch):
    assert analyse_windows(monkeypatch, [7.2, 7.2]) == []
    assert analyse_windows(monkeypatch, [7.2, 7.2, 4.0]) == []
    assert analyse_windows(monkeypatch, [7.2, 7.2, 4.0, 7.2, 7.2]) == []
    assert len(analyse_windows(monkeypatch, [7.2, 7.2, 4.0, 7.2, 7.2, 7.2])) == 1


def test_t03_silent_sensor():
    readings = [{"ts": (NOW - timedelta(minutes=30)).isoformat(), "value": 2}]
    assert "sensor_silent" not in check_sensor_health(readings, NOW - timedelta(minutes=1))
    assert "sensor_silent" in check_sensor_health(readings, NOW)
    # The CLI must also persist the detected alert, not just print it.
    storage.save_records("readings", [{**readings[0], "sensor_id": "S1", "asset_id": "A1"}])
    main.check_health()
    assert any(a["type"] == "sensor_silent" for a in storage.load_records("alerts"))


def test_t04_work_order_due_time(monkeypatch):
    from workorders.create import create_work_order
    alert = {"alert_id": "AL1", "asset_id": "A1", "type": "threshold", "indicator": "vibration_rms", "status": "new"}
    storage.save_records("alerts", [alert])
    monkeypatch.setattr(main, "_prompt", lambda *args: "1")
    monkeypatch.setattr(main, "create_work_order", lambda alert, asset: create_work_order(alert, asset, NOW))
    main.confirm_alert_and_create_order()
    order, = storage.load_records("work_orders")
    assert order["due_by"] == "2026-01-11T10:00:00"
    confirmed, = storage.load_records("alerts")
    assert confirmed["status"] == "confirmed"
    assert confirmed["work_order_id"] == order["work_order_id"]


def test_t05_evaluation_metrics():
    failures = [{"asset_id": f"A{i}", "failed_at": NOW.isoformat()} for i in range(10)]
    alerts = [{"asset_id": f"A{i}", "raised_at": (NOW-timedelta(days=2)).isoformat(), "type": "threshold", "status":"confirmed"} for i in range(8)]
    alerts += [{"asset_id": "A0", "raised_at": (NOW-timedelta(days=20+i)).isoformat(), "type": "threshold"} for i in range(2)]
    result = evaluate_alerts(alerts, failures)
    assert result["true_alerts"] == 8
    assert result["false_alerts"] == 2
    assert result["precision"] == pytest.approx(8/10)
    assert result["recall"] == pytest.approx(8/10)
    assert result["median_lead_hours"] == 48


def test_t06_false_alarm_budget(monkeypatch):
    alerts = [{"asset_id": "A1", "status": "false_alarm", "type": "anomaly", "raised_at": (NOW-timedelta(days=i)).isoformat()} for i in range(1,4)]
    assert threshold_for_asset(alerts[:2], "A1", 0.70, NOW) == (0.70, None)
    threshold, expiry = threshold_for_asset(alerts, "A1", 0.70, NOW)
    assert threshold == pytest.approx(0.75)
    assert expiry == (NOW+timedelta(days=6)).isoformat()
    storage.save_records("alerts", alerts)
    analyse_windows(monkeypatch, [7.2, 7.2, 7.2])
    assert len(storage.load_records("reviews")) == 1
    assert not any(a["type"] == "false_alarm_review" for a in storage.load_records("alerts"))


def test_t07_kurtosis():
    def feature(values):
        return calculate_window_features("A1", [{"indicator": "vibration_rms", "value": v, "ts": NOW.isoformat(), "valid": True} for v in values])
    sine = [sin(tau*i/100) for i in range(100)]
    impulse = sine.copy()
    impulse[25] += 20
    assert feature(sine).vibration_kurtosis == pytest.approx(1.5, abs=0.01)
    assert feature(impulse).vibration_kurtosis > 3


def test_t08_invalid_readings():
    storage.save_records("assets", [{**ASSET,"sensors":[{"sensor_id":"S1","indicator":"vibration_rms"}]}])
    readings = [Reading("S1", "A1", "vibration_rms", (NOW+timedelta(seconds=i)).isoformat(), v) for i,v in enumerate([3.0, -1.0])]
    assert ingest_readings(readings) == (1, 1)
    stored = storage.load_records("readings")
    assert len(stored) == 2
    assert stored[1]["value"] == -1
    assert stored[1]["valid"] is False
    assert calculate_window_features("A1", stored).vibration_rms == pytest.approx(3.0)
