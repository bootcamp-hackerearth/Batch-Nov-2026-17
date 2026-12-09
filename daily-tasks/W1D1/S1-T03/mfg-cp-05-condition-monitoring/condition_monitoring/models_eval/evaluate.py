"""F-08/R-07: evaluate alerts against labelled equipment failures."""
from datetime import datetime, timedelta, timezone
from statistics import median


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def evaluate_model(alerts: list[dict], failures: list[dict],
                   test_start: datetime, test_end: datetime,
                   false_alarm_budget_per_asset_week: int = 2) -> dict:
    """Match each alert to at most one failure occurring within the next 14 days."""
    if test_start.tzinfo is None:
        test_start = test_start.replace(tzinfo=timezone.utc)
    if test_end.tzinfo is None:
        test_end = test_end.replace(tzinfo=timezone.utc)

    test_alerts = [
        alert for alert in alerts
        if test_start <= _parse_time(alert["raised_at"]) <= test_end
    ]
    test_failures = [
        failure for failure in failures
        if test_start <= _parse_time(failure["failed_at"]) <= test_end
    ]

    matched_alerts: set[int] = set()
    matched_failures: set[int] = set()
    lead_hours = []

    # Match an alert to the earliest still-unmatched failure on the same asset.
    for alert_index, alert in enumerate(test_alerts):
        raised = _parse_time(alert["raised_at"])
        candidates = []
        for failure_index, failure in enumerate(test_failures):
            if failure_index in matched_failures or failure["asset_id"] != alert["asset_id"]:
                continue
            failed_at = _parse_time(failure["failed_at"])
            if timedelta(0) <= failed_at - raised <= timedelta(days=14):
                candidates.append((failed_at, failure_index))
        if candidates:
            failed_at, failure_index = min(candidates)
            matched_alerts.add(alert_index)
            matched_failures.add(failure_index)
            lead_hours.append((failed_at - raised).total_seconds() / 3600)

    true_alerts = len(matched_alerts)
    false_alarms = len(test_alerts) - true_alerts
    precision = true_alerts / len(test_alerts) if test_alerts else 0.0
    recall = true_alerts / len(test_failures) if test_failures else 0.0

    return {
        "alerts": len(test_alerts),
        "labelled_failures": len(test_failures),
        "true_alerts": true_alerts,
        "false_alarms": false_alarms,
        "missed_failures": len(test_failures) - len(matched_failures),
        "precision": precision,
        "recall": recall,
        "median_lead_hours": median(lead_hours) if lead_hours else 0.0,
        "false_alarm_budget_per_asset_week": false_alarm_budget_per_asset_week,
    }


def should_promote(candidate: dict, current: dict) -> bool:
    """Promote only if recall improves at the same false-alarm rate."""
    return (
        candidate["false_alarm_rate"] == current["false_alarm_rate"]
        and candidate["recall_at_budget"] > current["recall_at_budget"]
    )
