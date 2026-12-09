"""Additional acceptance tests for the complete Sprint 1 workflow."""
from datetime import datetime, timedelta, timezone

import pytest

from condition_monitoring.ingest.validity import validate_reading
from condition_monitoring.ingest.readings import ingest_readings
from condition_monitoring.detection.health import check_sensor_health
from condition_monitoring.detection.anomaly import train_asset_model, anomaly_alerts, score_window
from condition_monitoring.models_eval.evaluate import evaluate_model
from condition_monitoring.models import Asset, Sensor
from condition_monitoring.storage import load_records, save_records
import condition_monitoring.service as service


def test_bad_timestamp_is_marked_invalid():
    result = validate_reading({
        "sensor_id": "S-1", "asset_id": "A-1",
        "indicator": "vibration_rms", "value": 4.2, "ts": "not-a-date",
    })
    assert result["valid"] is False
    assert result["invalid_reason"] == "timestamp_invalid"


def test_ingestion_rejects_duplicate_and_missing_timestamp():
    accepted, invalid = ingest_readings([
        {"sensor_id": "S-1", "asset_id": "A-1", "indicator": "current",
         "value": 2.0, "ts": "2026-12-01T10:00:00+00:00"},
        {"sensor_id": "S-1", "asset_id": "A-1", "indicator": "current",
         "value": 2.0, "ts": "2026-12-01T10:00:00+00:00"},
        {"sensor_id": "S-2", "asset_id": "A-1", "indicator": "current", "value": 3.0},
    ])
    assert (accepted, invalid) == (1, 2)
    assert len(load_records("readings")) == 1


def test_sensor_health_detects_silent_and_stuck():
    now = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
    readings = [
        {"sensor_id": "silent", "ts": (now-timedelta(minutes=40)).isoformat(),
         "value": 1, "valid": True},
        {"sensor_id": "stuck", "ts": (now-timedelta(minutes=65)).isoformat(),
         "value": 7, "valid": True},
        {"sensor_id": "stuck", "ts": (now-timedelta(minutes=1)).isoformat(),
         "value": 7, "valid": True},
    ]
    issues = check_sensor_health(readings, now)
    assert {issue["type"] for issue in issues} == {"sensor_silent", "sensor_stuck"}


def test_service_persists_health_alerts_without_duplicates(monkeypatch):
    monkeypatch.setattr(service, "DATA_DIR", service.DATA_DIR)
    service.add_asset(Asset("A-1", "Motor", "II", "A", "2024-01-01"))
    service.add_sensor(Sensor("S-1", "A-1", "temperature", "C"))
    now = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
    save_records("readings", [{
        "sensor_id": "S-1", "asset_id": "A-1", "indicator": "temperature",
        "value": 50, "valid": True,
        "ts": (now-timedelta(minutes=45)).isoformat(),
    }])
    service.sensor_health(now)
    first_count = len(load_records("alerts"))
    service.sensor_health(now)
    assert first_count == 1
    assert len(load_records("alerts")) == 1
    assert load_records("alerts")[0]["type"] == "sensor_silent"


def test_isolation_forest_requires_fourteen_days_and_scores_between_zero_and_one():
    now = datetime(2026, 12, 9, tzinfo=timezone.utc)
    windows = []
    for day in range(16):
        windows.append({
            "asset_id": "A-1",
            "window_end": (now-timedelta(days=15-day)).isoformat(),
            "vibration_rms": 4.0 + day * 0.01,
            "vibration_peak": 5.0 + day * 0.01,
            "vibration_kurtosis": 2.0,
            "temperature_mean": 60.0,
            "temperature_slope": 0.1,
            "current_mean": 10.0,
        })
    model = train_asset_model(windows, [], "A-1")
    score = score_window(model, windows[-1])
    assert 0.0 <= score <= 1.0

    with pytest.raises(ValueError, match="14 days"):
        train_asset_model(windows[:5], [], "A-1")


def test_three_high_anomaly_windows_create_alert():
    windows = [
        {"asset_id": "A-1", "window_end": f"2026-12-09T10:{minute:02d}:00+00:00",
         "anomaly_score": 0.8}
        for minute in (0, 10, 20)
    ]
    alerts = anomaly_alerts("A-1", windows, threshold=0.7)
    assert len(alerts) == 1
    assert alerts[0]["type"] == "anomaly"


def test_evaluation_matches_each_alert_and_failure_once():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 2, 1, tzinfo=timezone.utc)
    alerts = [
        {"asset_id": "A-1", "alert_id": "AL-1", "raised_at": "2026-01-02T00:00:00+00:00"},
        {"asset_id": "A-1", "alert_id": "AL-2", "raised_at": "2026-01-03T00:00:00+00:00"},
    ]
    failures = [
        {"asset_id": "A-1", "failed_at": "2026-01-05T00:00:00+00:00"},
    ]
    report = evaluate_model(alerts, failures, start, end)
    assert report["true_alerts"] == 1
    assert report["false_alarms"] == 1
    assert report["missed_failures"] == 0
    assert report["precision"] == 0.5
    assert report["recall"] == 1.0


def test_confirmed_alert_cannot_create_second_work_order():
    service.add_asset(Asset("A-2", "Pump", "I", "B", "2024-01-01"))
    save_records("alerts", [{
        "alert_id": "AL-2", "asset_id": "A-2", "type": "threshold",
        "indicator": "vibration_rms", "raised_at": "2026-12-09T10:00:00+00:00",
        "status": "new", "work_order_id": None,
    }])
    order = service.confirm_alert("AL-2", "Inspect bearing")
    assert order["priority"] == "B"
    assert datetime.fromisoformat(order["due_by"]) - datetime.fromisoformat(order["created_at"]) == timedelta(hours=72)
    with pytest.raises(ValueError, match="Only a new alert"):
        service.confirm_alert("AL-2")
    assert len(load_records("work_orders")) == 1


def test_service_trains_and_uses_asset_model(monkeypatch):
    import condition_monitoring.storage as storage

    monkeypatch.setattr(service, "DATA_DIR", storage.DATA_DIR)
    service.add_asset(Asset("A-3", "Fan", "II", "C", "2024-01-01"))
    now = datetime.now(timezone.utc)
    windows = []
    for day in range(16):
        windows.append({
            "asset_id": "A-3",
            "window_end": (now-timedelta(days=15-day)).isoformat(),
            "vibration_rms": 3.0 + day * 0.02,
            "vibration_peak": 4.0 + day * 0.02,
            "vibration_kurtosis": 2.0,
            "temperature_mean": 55.0,
            "temperature_slope": 0.1,
            "current_mean": 8.0,
            "anomaly_score": 0.0,
        })
    save_records("windows", windows)
    metadata = service.train_model_for_asset("A-3")
    assert metadata["asset_id"] == "A-3"

    save_records("readings", [{
        "sensor_id": "S-3", "asset_id": "A-3",
        "indicator": "vibration_rms", "value": 4.2,
        "ts": now.isoformat(), "valid": True,
    }])
    feature, _ = service.analyse_asset("A-3")
    assert 0.0 <= feature["anomaly_score"] <= 1.0


def test_anomaly_threshold_can_be_raised_by_false_alarm_budget():
    windows = [
        {"asset_id": "A-1", "window_end": f"2026-12-09T10:{minute:02d}:00+00:00",
         "anomaly_score": 0.72}
        for minute in (0, 10, 20)
    ]
    assert len(anomaly_alerts("A-1", windows, threshold=0.70)) == 1
    assert anomaly_alerts("A-1", windows, threshold=0.75) == []


def test_continuous_anomaly_run_creates_one_alert():
    windows = [
        {"asset_id": "A-1", "window_end": f"2026-12-09T10:{minute:02d}:00+00:00",
         "anomaly_score": 0.8}
        for minute in (0, 10, 20, 30)
    ]
    assert len(anomaly_alerts("A-1", windows, threshold=0.7)) == 1
