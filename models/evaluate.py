"""F-08 Model evaluation (pure functions): precision and recall.
Lead time and the baseline comparison are in models/report.py.

An alert is a TRUE POSITIVE if the same asset fails within HORIZON_DAYS after it.
A failure is DETECTED if at least one such alert exists before it.
Only predictive alerts (threshold, anomaly) are evaluated; sensor_silent and
sensor_stuck are health alerts, not failure predictions.
"""
from datetime import timedelta
from statistics import median

from timeutils import to_datetime

HORIZON_DAYS = 14          # check against TDD section 15
PREDICTIVE_TYPES = ("threshold", "anomaly")


def _predictive(alerts):
    return [alert for alert in alerts if alert.type in PREDICTIVE_TYPES]


def _in_period(moment, start, end):
    moment = to_datetime(moment)
    if start is not None and moment < to_datetime(start):
        return False
    if end is not None and moment > to_datetime(end):
        return False
    return True


def _warns_of(alert, failure, horizon_days):
    gap = to_datetime(failure.failed_at) - to_datetime(alert.raised_at)
    return (alert.asset_id == failure.asset_id
            and timedelta(0) <= gap <= timedelta(days=horizon_days))


def precision_recall(alerts, failures, horizon_days=HORIZON_DAYS,
                     start=None, end=None):
    """Return {"tp", "fp", "fn", "precision", "recall"} for the test period."""
    alerts = [a for a in _predictive(alerts) if _in_period(a.raised_at, start, end)]
    failures = [f for f in failures if _in_period(f.failed_at, start, end)]

    true_alerts = sum(
        1 for alert in alerts
        if any(_warns_of(alert, failure, horizon_days) for failure in failures)
    )
    found_failures = sum(
        1 for failure in failures
        if any(_warns_of(alert, failure, horizon_days) for alert in alerts)
    )

    false_alerts = len(alerts) - true_alerts
    missed = len(failures) - found_failures

    return {
        "tp": true_alerts,
        "fp": false_alerts,
        "fn": missed,
        "precision": true_alerts / len(alerts) if alerts else 0.0,
        "recall": found_failures / len(failures) if failures else 0.0,
    }
