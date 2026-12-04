"""Evaluate alerts against labelled equipment failures."""

from datetime import datetime, timedelta
from statistics import median


def evaluate_alerts(alerts: list[dict], failures: list[dict]) -> dict[str, float | int]:
    """Use the TDD's 14-day matching window for precision, recall and lead time."""
    condition_alerts = [a for a in alerts if a.get("type") in {"threshold", "anomaly"} or "type" not in a]
    true_alerts = 0
    false_alerts = 0
    for alert in condition_alerts:
        raised = datetime.fromisoformat(alert["raised_at"])
        matched = alert.get("status") != "false_alarm" and any(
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
            first_alert = min(matching)
            lead_hours.append((failed_at - first_alert).total_seconds() / 3600)

    total_alerts = true_alerts + false_alerts
    precision = true_alerts / total_alerts if total_alerts else 0.0
    recall = detected_failures / len(failures) if failures else 0.0
    # Count false alarms by asset-week using ISO calendar weeks.
    weekly_false_alarms: dict[tuple[str, int, int], int] = {}
    for alert in condition_alerts:
        if alert.get("status") == "false_alarm":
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
        "recall_at_budget": recall if max(weekly_false_alarms.values(), default=0) <= 2 else 0.0,
    }
