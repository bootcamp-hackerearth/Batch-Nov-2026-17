"""F-08: lead time per asset class and detector-vs-baseline comparison."""
from statistics import median

from models.evaluate import (HORIZON_DAYS, _predictive, _warns_of,
                             precision_recall)
from timeutils import to_datetime


def lead_times_hours(alerts, failures, horizon_days=HORIZON_DAYS):
    """Hours from the FIRST CONFIRMED alert to the failure, per failure."""
    leads = {}
    for failure in failures:
        times = [
            to_datetime(alert.raised_at) for alert in _predictive(alerts)
            if alert.status == "confirmed" and _warns_of(alert, failure, horizon_days)
        ]
        if times:
            gap = to_datetime(failure.failed_at) - min(times)
            leads[failure.failure_id] = gap.total_seconds() / 3600
    return leads


def median_lead_by_class(alerts, failures, assets_by_id, horizon_days=HORIZON_DAYS):
    """Median lead time (hours) per machine class."""
    leads = lead_times_hours(alerts, failures, horizon_days)
    by_class = {}
    for failure in failures:
        if failure.failure_id in leads and failure.asset_id in assets_by_id:
            machine_class = assets_by_id[failure.asset_id].machine_class
            by_class.setdefault(machine_class, []).append(leads[failure.failure_id])

    return {machine_class: median(values) for machine_class, values in by_class.items()}


def evaluate_detector(alerts, baseline_alerts, failures, assets_by_id,
                      horizon_days=HORIZON_DAYS, start=None, end=None):
    """Detector vs threshold baseline on the same labelled failures."""
    return {
        "detector": precision_recall(alerts, failures, horizon_days, start, end),
        "baseline": precision_recall(baseline_alerts, failures, horizon_days, start, end),
        "median_lead_hours": median_lead_by_class(alerts, failures, assets_by_id, horizon_days),
    }
