"""TDD Section 17 test plan: T-01 to T-08, one test (or group) per ID.

Run from the condition-monitoring/ folder:  python -m pytest tests/test_tdd_t01_t08.py -v
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import pytest

from budget.false_alarms import (
    BUMP_WINDOW,
    count_weekly_false_alarms,
    effective_anomaly_threshold,
)
from detection.health import check_sensor_silent
from detection.thresholds import check_vibration_threshold
from entities import Alert, Asset, Reading, Sensor, WindowFeature
from features.windows import (
    STEP,
    FeatureStore,
    _kurtosis,
    compute_for_asset,
    compute_window_features,
)
from ingest.readings import ReadingStore
from ingest.validity import validate_reading
from models.evaluate import evaluate
from workorders.create import create_corrective_work_order

T0 = datetime(2026, 12, 4, 10, 0, 0, tzinfo=timezone.utc)


def _windows(asset_id: str, values: list[float]) -> FeatureStore:
    """FeatureStore with one 10-minute window per value of vibration_rms."""
    store = FeatureStore()
    for i, v in enumerate(values):
        store.add(WindowFeature(asset_id=asset_id, window_end=T0 + STEP * i, vibration_rms=v))
    return store


# --------------------------------------------------------------------------- T-01
def test_t01_threshold_class_ii_three_windows_creates_alert() -> None:
    asset = Asset("M1", "Pump 1", "Class II", "A")
    alert = check_vibration_threshold(asset, _windows("M1", [7.2, 7.2, 7.2]))

    assert alert is not None
    assert alert.alert_type == "threshold"
    assert alert.indicator == "vibration_rms"
    assert alert.asset_id == "M1"
    assert alert.status == "new"
    assert alert.raised_at == T0 + STEP * 2  # raised on the third window


# --------------------------------------------------------------------------- T-02
def test_t02_persistence_two_windows_then_normal_no_alert() -> None:
    asset = Asset("M1", "Pump 1", "Class II", "A")
    assert check_vibration_threshold(asset, _windows("M1", [7.2, 7.2, 3.0])) is None


def test_t02_persistence_two_windows_only_no_alert() -> None:
    asset = Asset("M1", "Pump 1", "Class II", "A")
    assert check_vibration_threshold(asset, _windows("M1", [7.2, 7.2])) is None


def test_t02_persistence_three_windows_alert() -> None:
    asset = Asset("M1", "Pump 1", "Class II", "A")
    assert check_vibration_threshold(asset, _windows("M1", [7.2, 7.2, 7.2])) is not None


def test_t02_persistence_gap_between_windows_no_alert() -> None:
    """Three exceedances that are not back-to-back are not 'consecutive'."""
    asset = Asset("M1", "Pump 1", "Class II", "A")
    store = FeatureStore()
    for minutes in (0, 10, 30):  # missing the 20-minute window
        store.add(WindowFeature("M1", T0 + timedelta(minutes=minutes), vibration_rms=7.2))
    assert check_vibration_threshold(asset, store) is None


# --------------------------------------------------------------------------- T-03
def test_t03_silent_sensor_no_readings_for_30_minutes() -> None:
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    last = Reading("S1", T0, 2.1)

    alert = check_sensor_silent(sensor, [last], now=T0 + timedelta(minutes=30))
    assert alert is not None
    assert alert.alert_type == "sensor_silent"
    assert alert.asset_id == "M1"
    assert alert.indicator == "vibration_rms"


def test_t03_not_silent_before_30_minutes() -> None:
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    last = Reading("S1", T0, 2.1)
    assert check_sensor_silent(sensor, [last], now=T0 + timedelta(minutes=29, seconds=59)) is None


def test_t03_sensor_with_no_readings_at_all_is_silent() -> None:
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    alert = check_sensor_silent(sensor, [], now=T0)
    assert alert is not None and alert.alert_type == "sensor_silent"


# --------------------------------------------------------------------------- T-04
@pytest.mark.parametrize(
    "criticality, expected_delta",
    [("A", timedelta(hours=24)), ("B", timedelta(hours=72)), ("C", timedelta(days=7))],
)
def test_t04_work_order_due_time(criticality: str, expected_delta: timedelta) -> None:
    confirmed_at = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    alert = Alert("al-1", "M1", "threshold", "vibration_rms", confirmed_at, "confirmed")

    wo = create_corrective_work_order(alert, criticality=criticality, created_at=confirmed_at)

    assert wo is not None
    assert wo["due_by"] == confirmed_at + expected_delta
    assert alert.work_order_id == wo["work_order_id"]


def test_t04_criticality_a_confirmed_at_1000_is_due_1000_next_day() -> None:
    confirmed_at = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    alert = Alert("al-1", "M1", "threshold", "vibration_rms", confirmed_at, "confirmed")
    wo = create_corrective_work_order(alert, criticality="A", created_at=confirmed_at)
    assert wo["due_by"] == datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)


def test_t04_no_work_order_unless_alert_confirmed() -> None:
    alert = Alert("al-1", "M1", "threshold", "vibration_rms", T0, "new")
    assert create_corrective_work_order(alert, criticality="A", created_at=T0) is None


# --------------------------------------------------------------------------- T-05
def test_t05_evaluation_metrics_equal_hand_counts() -> None:
    """10 labelled failures; every number below is counted by hand.

    Failures F0..F9 (asset F0..F9) all fail at FAIL.
      F0-F6 : alert 48 h before failure                      -> 7 true alerts, 7 caught
      F7    : alert 20 days before failure (outside 14 days) -> false alarm, NOT caught
      F8,F9 : no alert at all                                -> missed
    Plus 3 false alarms on asset X (no failure on X).

    alerts = 7 + 1 + 3 = 11, true alerts = 7  -> precision = 7/11
    recall = 7 caught / 10 failures = 0.7
    median lead = 48 h (all caught failures have the same lead)
    """
    fail = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
    failures = [(f"F{i}", fail) for i in range(10)]

    alerts = [(f"F{i}", fail - timedelta(hours=48)) for i in range(7)]
    alerts.append(("F7", fail - timedelta(days=20)))
    alerts += [("X", fail - timedelta(days=d)) for d in (1, 3, 5)]

    m = evaluate(alerts, failures)

    assert m["precision"] == pytest.approx(7 / 11)
    assert m["recall"] == pytest.approx(0.7)
    assert m["median_lead_hours"] == pytest.approx(48.0)
    assert len(m["false_alarms"]) == 4


def test_t05_median_lead_uses_first_alert_and_median_of_leads() -> None:
    fail = datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)
    failures = [("A", fail), ("B", fail), ("C", fail)]
    alerts = [
        ("A", fail - timedelta(hours=10)),
        ("A", fail - timedelta(hours=100)),  # first alert for A -> lead 100
        ("B", fail - timedelta(hours=20)),   # lead 20
        ("C", fail - timedelta(hours=60)),   # lead 60
    ]
    m = evaluate(alerts, failures)
    assert m["median_lead_hours"] == pytest.approx(60.0)  # median(20, 60, 100)
    assert m["recall"] == pytest.approx(1.0)


# --------------------------------------------------------------------------- T-06
def _false_alarm(i: int, raised_at: datetime) -> Alert:
    return Alert(f"fa{i}", "M1", "anomaly", "anomaly_score", raised_at, "false_alarm")


def test_t06_three_false_alarms_in_a_week_raise_threshold_by_005() -> None:
    now = T0 + timedelta(days=3)
    alerts = [_false_alarm(i, T0 + timedelta(days=i)) for i in range(3)]

    assert count_weekly_false_alarms(alerts, "M1", now) == 3
    assert effective_anomaly_threshold(alerts, "M1", now, base_threshold=0.70) == pytest.approx(0.75)


def test_t06_two_false_alarms_stay_within_budget_no_bump() -> None:
    now = T0 + timedelta(days=3)
    alerts = [_false_alarm(i, T0 + timedelta(days=i)) for i in range(2)]
    assert effective_anomaly_threshold(alerts, "M1", now, base_threshold=0.70) == pytest.approx(0.70)


def test_t06_other_assets_false_alarms_do_not_count() -> None:
    now = T0 + timedelta(days=3)
    alerts = [_false_alarm(i, T0 + timedelta(days=i)) for i in range(3)]
    assert effective_anomaly_threshold(alerts, "M2", now, base_threshold=0.70) == pytest.approx(0.70)


def test_t06_raised_threshold_lasts_7_days_then_reverts() -> None:
    """TDD: 'Threshold raised by 0.05 for 7 days'.

    Third false alarm at T0+2d. The raised threshold must be in force for 7 days
    after it (until T0+9d) and be back to 0.70 afterwards.
    """
    alerts = [_false_alarm(i, T0 + timedelta(days=i)) for i in range(3)]  # last at T0+2d
    third = T0 + timedelta(days=2)

    assert BUMP_WINDOW == timedelta(days=7)
    assert effective_anomaly_threshold(alerts, "M1", third + timedelta(days=6, hours=23)) == pytest.approx(0.75)
    assert effective_anomaly_threshold(alerts, "M1", third + timedelta(days=7, hours=1)) == pytest.approx(0.70)


def test_t06_review_task_created_when_budget_exceeded() -> None:
    """TDD: 'review task created'. The repo has no review-task function yet.

    Expected API (add to budget/false_alarms.py):
        create_review_task(alerts, asset_id, as_of) -> dict | None
    returning a task for the asset when false alarms in the week exceed the budget,
    and None otherwise.
    """
    try:
        from budget.false_alarms import create_review_task
    except ImportError:  # pragma: no cover
        pytest.fail("budget.false_alarms.create_review_task is not implemented (needed for T-06)")

    now = T0 + timedelta(days=3)
    alerts = [_false_alarm(i, T0 + timedelta(days=i)) for i in range(3)]
    task = create_review_task(alerts, "M1", now)
    assert task is not None and task["asset_id"] == "M1"
    assert create_review_task(alerts[:2], "M1", now) is None


# --------------------------------------------------------------------------- T-07
def _vibration_readings(values: list[float], sensor_id: str = "S1") -> list[Reading]:
    """1 Hz readings ending exactly at T0 (window (T0-60min, T0])."""
    n = len(values)
    return [Reading(sensor_id, T0 - timedelta(seconds=n - 1 - i), v) for i, v in enumerate(values)]


def _sine(n: int = 3600, period: int = 60, offset: float = 5.0) -> list[float]:
    return [offset + math.sin(2 * math.pi * i / period) for i in range(n)]


def test_t07_kurtosis_pure_sine_is_about_1_5() -> None:
    assert _kurtosis(_sine()) == pytest.approx(1.5, abs=0.05)


def test_t07_kurtosis_sine_with_impulses_is_above_3() -> None:
    signal = _sine()
    for i in range(100, 3600, 400):  # 9 impulses
        signal[i] += 15.0
    assert _kurtosis(signal) > 3.0


def test_t07_kurtosis_through_window_features() -> None:
    pure = compute_window_features("M1", _vibration_readings(_sine()), [], [], T0)
    assert pure.vibration_kurtosis == pytest.approx(1.5, abs=0.05)

    spiky = _sine()
    for i in range(100, 3600, 400):
        spiky[i] += 15.0
    imp = compute_window_features("M1", _vibration_readings(spiky), [], [], T0)
    assert imp.vibration_kurtosis > 3.0


def test_t07_kurtosis_of_constant_signal_is_none_not_zero() -> None:
    assert _kurtosis([2.0] * 100) is None

@pytest.mark.parametrize("indicator, check_text", [
    ("vibration_rms", "Inspect bearing and shaft alignment; check lubrication."),
    ("temperature", "Check cooling, lubrication and bearing wear."),
    ("anomaly_score", "Full condition inspection; compare to healthy baseline."),
    ("something_else", "Inspect the sensor and cabling."),
])
def test_f07_work_order_has_trend_chart_ref_and_recommended_check(indicator, check_text):
    raised = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    alert = Alert("al-1", "M1", "threshold", indicator, raised, "confirmed")
    wo = create_corrective_work_order(alert, criticality="A", created_at=raised)
    assert wo["asset_id"] == "M1" and wo["indicator"] == indicator
    assert wo["recommended_check"] == check_text
    assert wo["trend_chart_ref"] == f"trend/M1/{indicator}/2026-12-04T10:00"
# --------------------------------------------------------------------------- T-08
def _store_with_vibration_sensor() -> tuple[ReadingStore, Sensor]:
    store = ReadingStore()
    store.register_asset(Asset("M1", "Pump 1", "Class II", "A"))
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    store.register_sensor(sensor)
    return store, sensor


def test_t08_negative_vibration_is_marked_invalid() -> None:
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    r = validate_reading(Reading("S1", T0, -1.0, valid=True), sensor)
    assert r.valid is False


def test_t08_invalid_reading_is_stored_but_excluded_from_features() -> None:
    store, sensor = _store_with_vibration_sensor()
    bad = validate_reading(Reading("S1", T0 - timedelta(minutes=1), -1.0), sensor)
    good1 = validate_reading(Reading("S1", T0 - timedelta(minutes=2), 2.0), sensor)
    good2 = validate_reading(Reading("S1", T0 - timedelta(minutes=3), 4.0), sensor)

    assert store.ingest([bad, good1, good2]) == 3  # all three are stored

    stored = store.get_readings("M1", "vibration_rms", T0 - timedelta(hours=1), T0)
    assert [r.valid for r in stored] == [True, True, False]  # stored, flagged invalid

    feat = compute_for_asset(store, "M1", T0)
    assert feat.vibration_rms == pytest.approx(3.0)  # mean(2, 4); -1 excluded
    assert feat.vibration_peak == pytest.approx(4.0)


def test_t08_only_invalid_readings_give_none_not_zero() -> None:
    store, sensor = _store_with_vibration_sensor()
    bad = validate_reading(Reading("S1", T0 - timedelta(minutes=1), -1.0), sensor)
    store.ingest([bad])
    assert compute_for_asset(store, "M1", T0).vibration_rms is None


def test_t08_non_finite_value_is_invalid() -> None:
    sensor = Sensor("S1", "M1", "vibration_rms", "mm/s")
    assert validate_reading(Reading("S1", T0, float("nan")), sensor).valid is False
    assert validate_reading(Reading("S1", T0, float("inf")), sensor).valid is False
