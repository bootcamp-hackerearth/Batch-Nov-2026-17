"""Evaluate alerts against labelled equipment failures."""

from datetime import datetime, timedelta
from statistics import median
from config import FALSE_ALARM_BUDGET_WEEK


def evaluate_alerts(alerts: list[dict], failures: list[dict], alert_type=None, asset_classes=None, test_from=None, test_to=None) -> dict[str, float | int]:
    """Use the TDD's 14-day matching window for precision, recall and lead time."""
    condition_alerts = [a for a in alerts if a.get("type") in {"threshold", "anomaly"} or "type" not in a]
    def in_period(stamp):
        dt = datetime.fromisoformat(stamp)
        return (test_from is None or dt >= test_from) and (test_to is None or dt <= test_to)
    condition_alerts = [a for a in condition_alerts if (alert_type is None or a.get("type") == alert_type) and in_period(a["raised_at"])]
    failures = [f for f in failures if in_period(f["failed_at"])]
    by_class = {}
    true_alerts = 0
    false_alerts = 0
    for alert in condition_alerts:
        raised = datetime.fromisoformat(alert["raised_at"])
        matched = any(
            failure["asset_id"] == alert["asset_id"]
            and raised <= datetime.fromisoformat(failure["failed_at"]) <= raised + timedelta(days=14)
            for failure in failures
        )
        if matched:
            true_alerts += 1
        else:
            false_alerts += 1

    lead_hours: list[float] = []
    detected_failures = 0
    for failure in failures:
        failed_at = datetime.fromisoformat(failure["failed_at"])
        matching = [
            datetime.fromisoformat(alert["raised_at"])
            for alert in condition_alerts
            if alert["asset_id"] == failure["asset_id"]
            and failed_at - timedelta(days=14) <= datetime.fromisoformat(alert["raised_at"]) <= failed_at
        ]
        if matching:
            detected_failures += 1
            confirmed = [datetime.fromisoformat(a["raised_at"]) for a in condition_alerts if a.get("status") == "confirmed" and a["asset_id"] == failure["asset_id"] and failed_at-timedelta(days=14) <= datetime.fromisoformat(a["raised_at"]) <= failed_at]
            if confirmed:
                lead = (failed_at-min(confirmed)).total_seconds()/3600
                lead_hours.append(lead)
                cls = (asset_classes or {}).get(failure["asset_id"], failure.get("machine_class"))
                if cls: by_class.setdefault(cls, []).append(lead)

    total_alerts = true_alerts + false_alerts
    precision = true_alerts / total_alerts if total_alerts else 0.0
    recall = detected_failures / len(failures) if failures else 0.0
    # Count false alarms by asset-week using ISO calendar weeks.
    weekly_false_alarms: dict[tuple[str, int, int], int] = {}
    for alert in condition_alerts:
        if not any(f["asset_id"] == alert["asset_id"] and datetime.fromisoformat(alert["raised_at"]) <= datetime.fromisoformat(f["failed_at"]) <= datetime.fromisoformat(alert["raised_at"])+timedelta(days=14) for f in failures):
            stamp = datetime.fromisoformat(alert["raised_at"])
            year, week, _ = stamp.isocalendar()
            key = (alert["asset_id"], year, week)
            weekly_false_alarms[key] = weekly_false_alarms.get(key, 0) + 1
    false_alarm_rate = false_alerts / total_alerts if total_alerts else 0.0
    return {
        "true_alerts": true_alerts,
        "false_alerts": false_alerts,
        "detected_failures": detected_failures,
        "total_alerts": total_alerts,
        "total_failures": len(failures),
        "precision": precision,
        "recall": recall,
        "false_alarm_rate": false_alarm_rate,
        "false_alarms_per_asset_week": max(weekly_false_alarms.values(), default=0),
        "median_lead_hours": median(lead_hours) if lead_hours else 0.0,
        "median_lead_hours_by_class": {k: median(v) for k,v in by_class.items()},
        "recall_at_budget": recall if max(weekly_false_alarms.values(), default=0) <= FALSE_ALARM_BUDGET_WEEK else 0.0,
    }


def sweep_thresholds(features_by_asset, assets, failures, thresholds, test_from, test_to):
    """Replay each candidate on the same labelled test period, without training."""
    from detection.replay import replay
    rows = []
    for threshold in sorted(set(thresholds)):
        alerts = []
        for asset in assets:
            features = [f for f in features_by_asset.get(asset['asset_id'], []) if test_from <= datetime.fromisoformat(f.window_end) <= test_to]
            replay(features, asset, alerts, lambda _: threshold)
        result = evaluate_alerts(alerts, failures, alert_type='anomaly', asset_classes={a['asset_id']:a['class'] for a in assets}, test_from=test_from, test_to=test_to)
        rows.append(dict(result, threshold=threshold))
    eligible = [r for r in rows if r['false_alarms_per_asset_week'] <= FALSE_ALARM_BUDGET_WEEK]
    return {'candidates':rows,'recall_at_budget':max((r['recall'] for r in eligible),default=0.0)}


def promotion_allowed(candidate, incumbent):
    """R-07, same-budget reading: both configurations are measured on the same test
    period against the same false alarm budget (FALSE_ALARM_BUDGET_WEEK per asset per
    week). recall_at_budget is 0 for a configuration that exceeds the budget, so a
    candidate is promoted only when it stays within the budget and finds strictly
    more failures. Two different thresholds never have an identical false alarm rate,
    so requiring equal rates (the earlier reading) could never promote anything."""
    return candidate['recall_at_budget'] > incumbent['recall_at_budget']
