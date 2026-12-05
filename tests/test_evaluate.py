from datetime import timedelta

import pytest

from models.entities import Alert, FailureEvent
from tests.helpers import T0, make_asset
from models.evaluate import precision_recall


def alert(n, day, asset_id="A001", status="confirmed", kind="threshold"):
    when = (T0 + timedelta(days=day)).isoformat()
    return Alert(f"ALT{n}", asset_id, kind, "vibration_rms", when, status=status)


def failure(n, day, asset_id="A001"):
    when = (T0 + timedelta(days=day)).isoformat()
    return FailureEvent(f"F{n}", asset_id, when, "bearing")


def test_precision_and_recall():
    """T-05 evaluation metrics: 2 of 3 alerts precede a failure; 2 of 3 failures were warned."""
    alerts = [alert(1, 0), alert(2, 20), alert(3, 40)]
    failures = [failure(1, 5), failure(2, 25), failure(3, 100)]
    result = precision_recall(alerts, failures)
    assert (result["tp"], result["fp"], result["fn"]) == (2, 1, 1)
    assert result["precision"] == pytest.approx(2 / 3)
    assert result["recall"] == pytest.approx(2 / 3)


def test_alert_after_the_failure_or_on_another_asset_does_not_count():
    alerts = [alert(1, 10), alert(2, 0, asset_id="A002")]
    result = precision_recall(alerts, [failure(1, 5)])
    assert result["tp"] == 0 and result["recall"] == 0.0


def test_alert_more_than_the_horizon_before_failure_does_not_count():
    assert precision_recall([alert(1, 0)], [failure(1, 15)])["tp"] == 0
    assert precision_recall([alert(1, 0)], [failure(1, 14)])["tp"] == 1


def test_health_alerts_are_not_failure_predictions():
    alerts = [alert(1, 0, kind="sensor_silent")]
    assert precision_recall(alerts, [failure(1, 1)])["recall"] == 0.0


def test_empty_inputs_do_not_divide_by_zero():
    assert precision_recall([], []) == {"tp": 0, "fp": 0, "fn": 0,
                                        "precision": 0.0, "recall": 0.0}


def test_test_period_filters_alerts_and_failures():
    alerts = [alert(1, 0), alert(2, 50)]
    failures = [failure(1, 5), failure(2, 55)]
    period = precision_recall(alerts, failures, start=T0 + timedelta(days=40),
                              end=T0 + timedelta(days=60))
    assert (period["tp"], period["fn"]) == (1, 0)
