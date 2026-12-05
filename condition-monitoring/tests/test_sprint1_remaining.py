"""Pytest unit tests for Sprint 1 remaining features and rules (R-01 to R-08, F-05 to F-08)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from detection.anomaly import check_anomaly_windows, should_raise_anomaly_alert
from budget.false_alarms import (
    count_weekly_false_alarms,
    effective_anomaly_threshold,
    has_reached_false_alarm_budget,
)
from detection.health import check_sensor_silent, check_sensor_stuck
from entities import Alert, Asset, Reading, Sensor, WindowFeature
from models.evaluate import can_promote_at_same_rate, evaluate_in_period
from features.windows import FeatureStore, STEP
from ingest.validity import filter_valid_readings, validate_reading
from detection.thresholds import (
    check_temperature_threshold,
    check_vibration_threshold,
    vibration_limit,
)
from workorders.create import compute_due_by, create_corrective_work_order


def _ts(hour_offset: float = 0.0) -> datetime:
    base = datetime(2026, 12, 4, 10, 0, 0, tzinfo=timezone.utc)
    return base + timedelta(hours=hour_offset)


def test_false_alarm_budget_and_threshold_bump() -> None:
    alerts = [
        Alert("a1", "M1", "anomaly", "anomaly_score", _ts(-0.5), "false_alarm"),
        Alert("a2", "M1", "anomaly", "anomaly_score", _ts(-1.0), "false_alarm"),
        Alert("a3", "M1", "anomaly", "anomaly_score", _ts(-2.0), "false_alarm"),
    ]
    now = _ts(0.0)
    assert count_weekly_false_alarms(alerts, "M1", now) == 3
    assert has_reached_false_alarm_budget(alerts, "M1", now) is True
    assert effective_anomaly_threshold(alerts, "M1", now, base_threshold=0.70) == pytest.approx(0.75)


def test_sensor_silent_and_stuck() -> None:
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    old_reading = Reading("S1", _ts(0.0), 2.1, valid=True)
    silent_alert = check_sensor_silent(sensor, [old_reading], _ts(0.5))
    assert silent_alert is not None
    assert silent_alert.alert_type == "sensor_silent"

    stuck_readings = [
        Reading("S1", _ts(0.0), 3.0, valid=True),
        Reading("S1", _ts(1.0), 3.0, valid=True),
    ]
    stuck_alert = check_sensor_stuck(sensor, stuck_readings)
    assert stuck_alert is not None
    assert stuck_alert.alert_type == "sensor_stuck"


def test_work_order_creation_and_due_dates() -> None:
    created = _ts(0.0)
    assert compute_due_by(created, "A") == created + timedelta(hours=24)
    assert compute_due_by(created, "B") == created + timedelta(hours=72)
    assert compute_due_by(created, "C") == created + timedelta(days=7)

    alert = Alert("al-1", "M1", "threshold", "vibration_rms", created, "confirmed")
    wo = create_corrective_work_order(alert, criticality="A", created_at=created)
    assert wo is not None
    assert wo["due_by"] == created + timedelta(hours=24)
    assert alert.work_order_id == wo["work_order_id"]


def test_vibration_and_temperature_rules() -> None:
    assert vibration_limit("Class I") == pytest.approx(4.5)
    assert vibration_limit("Class II") == pytest.approx(7.1)

    asset_vib = Asset("M1", "Pump 1", "Class II", "A")
    f_store = FeatureStore()
    t0 = _ts(0.0)
    for idx in range(3):
        f_store.add(
            WindowFeature(
                asset_id="M1",
                window_end=t0 + STEP * idx,
                vibration_rms=7.2,
                temperature_mean=85.1,
            )
        )

    vib_alert = check_vibration_threshold(asset_vib, f_store)
    assert vib_alert is not None
    assert vib_alert.indicator == "vibration_rms"

    temp_alert = check_temperature_threshold(asset_vib, f_store)
    assert temp_alert is not None
    assert temp_alert.indicator == "temperature"

@pytest.mark.parametrize("values, expected", [
    ([130, 70, 70], False),      # single spike
    ([85, 85, 85], False),       # exactly at limit
    ([85.1, 85.1, 85.1], True),
    ([86, 90, 95], True),
    ([86, 90, 84.9], False),     # last window dips below
])
def test_temperature_requires_each_window_to_exceed_limit(values, expected):
    from detection.thresholds import should_raise_temperature_alert
    t0 = _ts(0.0)
    wins = [WindowFeature("M1", t0 + STEP * i, temperature_mean=v) for i, v in enumerate(values)]
    assert should_raise_temperature_alert(wins) is expected

def test_anomaly_evaluation_promotion_and_validity() -> None:
    assert should_raise_anomaly_alert([0.70, 0.72, 0.80], threshold=0.70) is True
    w_list = [
        WindowFeature("M1", _ts(0.0), anomaly_score=0.71),
        WindowFeature("M1", _ts(0.1667), anomaly_score=0.75),
        WindowFeature("M1", _ts(0.3333), anomaly_score=0.82),
    ]
    an_alert = check_anomaly_windows("M1", w_list)
    assert an_alert is not None
    assert an_alert.alert_type == "anomaly"

    metrics = evaluate_in_period(
        alerts=[("M1", _ts(0.0))],
        failures=[("M1", _ts(2.0))],
        test_from=_ts(-1.0),
        test_to=_ts(10.0),
    )
    assert metrics["precision"] == pytest.approx(1.0)
    assert metrics["recall"] == pytest.approx(1.0)

    assert can_promote_at_same_rate(
        {"false_alarm_rate": 0.04, "recall_at_budget": 0.85},
        {"false_alarm_rate": 0.04, "recall_at_budget": 0.75},
    ) is True

    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    bad = Reading("S1", _ts(0.0), -1.0, valid=True)
    good = Reading("S1", _ts(0.001), 2.5, valid=True)
    assert validate_reading(bad, sensor).valid is False
    assert len(filter_valid_readings([bad, good], {"S1": sensor})) == 1