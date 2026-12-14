from datetime import datetime, timedelta

import pytest

from models.entities import Reading, WindowFeature, Alert
from ingest.validity import is_valid_reading, validate_reading, InvalidReadingError
from ingest.readings import reading_batch, ingest_readings
from features.windows import calculate_window_features
from detection.anomaly import calculate_anomaly_score, is_anomalous
from detection.thresholds import threshold_conditions, has_three_consecutive
from detection.health import check_sensor_health
from budget.false_alarms import make_threshold_adjuster, count_false_alarms
from workorders.create import create_work_order
from evaluation.metrics import evaluate_alerts
from storage import save_records, load_records


def test_valid_vibration_reading():
    reading = Reading("S1", "A1", "vibration_rms", "2026-01-01T10:00:00", 2.5)
    assert is_valid_reading(reading) is True


def test_negative_reading_is_invalid():
    reading = Reading("S1", "A1", "vibration_rms", "2026-01-01T10:00:00", -1)
    assert validate_reading(reading).valid is False


def test_unknown_indicator_is_invalid():
    reading = Reading("S1", "A1", "pressure", "2026-01-01T10:00:00", 5)
    assert is_valid_reading(reading) is False


def test_generator_yields_validated_readings():
    records = [Reading("S1", "A1", "current", "2026-01-01T10:00:00", 4)]
    result = list(reading_batch(records))
    assert len(result) == 1
    assert result[0].valid is True


def test_ingest_counts_valid_and_invalid():
    from storage import save_records
    save_records("assets", [{"asset_id":"A1","sensors":[{"sensor_id":"S1","indicator":"current"}]}])
    records = [
        Reading("S1", "A1", "current", "2026-01-01T10:00:00", 4),
        Reading("S1", "A1", "current", "2026-01-01T10:00:01", -2),
    ]
    assert ingest_readings(records) == (1, 1)
    assert len(load_records("readings")) == 2


def test_window_feature_mean_peak_and_temp_mean():
    rows = [
        {"indicator": "vibration_rms", "value": 2.0, "ts": "2026-01-01T10:00:00", "valid": True},
        {"indicator": "vibration_rms", "value": 4.0, "ts": "2026-01-01T10:10:00", "valid": True},
        {"indicator": "temperature", "value": 60.0, "ts": "2026-01-01T10:00:00", "valid": True},
        {"indicator": "temperature", "value": 80.0, "ts": "2026-01-01T10:10:00", "valid": True},
        {"indicator": "current", "value": 8.0, "ts": "2026-01-01T10:10:00", "valid": True},
    ]
    feature = calculate_window_features("A1", rows)
    assert feature.vibration_rms == 3.0
    assert feature.vibration_peak == 4.0
    assert feature.temperature_mean == 70.0
    assert feature.current_mean == 8.0


def test_invalid_readings_are_excluded_from_features():
    rows = [
        {"indicator": "vibration_rms", "value": 3.0, "ts": "2026-01-01T10:00:00", "valid": True},
        {"indicator": "vibration_rms", "value": 100.0, "ts": "2026-01-01T10:01:00", "valid": False},
    ]
    assert calculate_window_features("A1", rows).vibration_rms == 3.0


@pytest.mark.parametrize("machine_class,limit", [("I", 4.5), ("II", 7.1)])
def test_class_vibration_limits(machine_class, limit):
    feature = WindowFeature("A1", "2026-01-01T10:00:00", limit + 1, limit + 1, 0, 40, 0, 2)
    assert "vibration_rms" in threshold_conditions(feature, machine_class)


def test_three_consecutive_persistence():
    assert has_three_consecutive([False, True, True, True]) is True
    assert has_three_consecutive([True, True, False]) is False


def test_anomaly_score_and_threshold():
    feature = WindowFeature("A1", "2026-01-01T10:00:00", 8.0, 8.0, 0, 50, 0, 5)
    score = calculate_anomaly_score(feature, "II")
    assert score >= 0.70
    assert score < 1.0
    assert is_anomalous(score) is True


def test_threshold_adjuster_closure():
    adjust = make_threshold_adjuster(0.70)
    assert adjust() == 0.70
    assert adjust(True) == pytest.approx(0.75)


def test_false_alarm_count():
    start = datetime(2026, 1, 5)
    alerts = [
        {"asset_id": "A1", "status": "false_alarm", "raised_at": "2026-01-06T10:00:00"},
        {"asset_id": "A1", "status": "new", "raised_at": "2026-01-06T11:00:00"},
        {"asset_id": "A2", "status": "false_alarm", "raised_at": "2026-01-06T12:00:00"},
    ]
    assert count_false_alarms(alerts, "A1", datetime(2026, 1, 7)) == 1


def test_silent_sensor_detection():
    now = datetime(2026, 1, 1, 12, 0)
    readings = [{"ts": "2026-01-01T11:00:00", "value": 4}]
    assert "sensor_silent" in check_sensor_health(readings, now)


def test_stuck_sensor_detection():
    now = datetime(2026, 1, 1, 12, 0)
    readings = [
        {"ts": "2026-01-01T10:00:00", "value": 4},
        {"ts": "2026-01-01T11:05:00", "value": 4},
    ]
    assert "sensor_stuck" not in check_sensor_health(readings, now)
    from datetime import timedelta
    readings = [{"ts": (now-timedelta(seconds=i)).isoformat(), "value": 4} for i in range(3601)]
    assert "sensor_stuck" in check_sensor_health(readings, now)


@pytest.mark.parametrize("criticality,hours", [("A", 24), ("B", 72), ("C", 168)])
def test_work_order_due_time(criticality, hours):
    created = datetime(2026, 1, 1, 10, 0)
    alert = {"alert_id": "AL1", "asset_id": "A1", "indicator": "temperature"}
    asset = {"asset_id": "A1", "name": "Motor", "criticality": criticality}
    order = create_work_order(alert, asset, created)
    due = datetime.fromisoformat(order["due_by"])
    assert due == created + timedelta(hours=hours)


def test_evaluation_precision_and_recall():
    alerts = [
        {"asset_id": "A1", "raised_at": "2026-01-01T10:00:00"},
        {"asset_id": "A2", "raised_at": "2026-01-01T10:00:00"},
    ]
    failures = [{"asset_id": "A1", "failed_at": "2026-01-03T10:00:00"}]
    result = evaluate_alerts(alerts, failures)
    assert result["precision"] == 0.5
    assert result["recall"] == 1.0


def test_alert_string_and_equality():
    first = Alert("AL1", "A1", "threshold", "vibration", "2026-01-01T10:00:00")
    second = Alert("AL1", "A2", "anomaly", "temperature", "2026-01-01T11:00:00")
    assert "AL1" in str(first)
    assert first == second


def test_json_storage_round_trip():
    save_records("assets", [{"asset_id": "A1"}])
    assert load_records("assets") == [{"asset_id": "A1"}]


def test_false_alarm_budget_raises_threshold_for_seven_days():
    from budget.false_alarms import threshold_for_asset
    now = datetime(2026, 1, 8, 12, 0)
    alerts = [
        {"asset_id": "A1", "status": "false_alarm", "raised_at": f"2026-01-0{day}T10:00:00"}
        for day in (2, 3, 4)
    ]
    threshold, expiry = threshold_for_asset(alerts, "A1", 0.70, now)
    assert threshold == pytest.approx(0.75)
    assert datetime.fromisoformat(expiry) == datetime(2026, 1, 11, 10, 0)


def test_normal_machine_values_do_not_raise_rule_based_anomaly():
    feature = WindowFeature("A2", "2026-01-01T10:00:00", 2.5, 2.5, 0, 60, 0, 8)
    score = calculate_anomaly_score(feature, "I")
    assert score == 0.0
    assert is_anomalous(score) is False


def test_cli_has_fourteen_actions_plus_exit():
    from main import menu_actions
    assert len(menu_actions()) == 14
    assert menu_actions()["14"][0] == "Generate model evaluation report"


def test_evaluation_includes_lead_time_and_false_alarm_metrics():
    alerts = [
        {"type": "threshold", "asset_id": "A1", "raised_at": "2026-01-01T10:00:00", "status": "confirmed"},
        {"type": "threshold", "asset_id": "A2", "raised_at": "2026-01-01T10:00:00", "status": "false_alarm"},
    ]
    failures = [{"asset_id": "A1", "failed_at": "2026-01-03T10:00:00"}]
    result = evaluate_alerts(alerts, failures)
    assert result["precision"] == 0.5
    assert result["recall"] == 1.0
    assert result["median_lead_hours"] == 48.0
    assert result["false_alarm_rate"] == 0.5
