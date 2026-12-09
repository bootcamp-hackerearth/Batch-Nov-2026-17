"""F-08/R-07: evaluate alerts against labelled failures."""
from datetime import datetime, timedelta
from statistics import median

def evaluate_model(alerts: list[dict], failures: list[dict],
                   test_start: datetime, test_end: datetime,
                   false_alarm_budget_per_asset_week: int = 2) -> dict:
    test_alerts = [a for a in alerts if test_start <= datetime.fromisoformat(a["raised_at"].replace("Z","+00:00")) <= test_end]
    test_failures = [f for f in failures if test_start <= datetime.fromisoformat(f["failed_at"].replace("Z","+00:00")) <= test_end]
    true_alerts = 0
    lead_hours = []
    false_alerts = 0
    matched_alert_ids = set()
    for failure in test_failures:
        failed_at = datetime.fromisoformat(failure["failed_at"].replace("Z","+00:00"))
        candidates = []
        for alert in test_alerts:
            if alert["asset_id"] != failure["asset_id"]: continue
            raised = datetime.fromisoformat(alert["raised_at"].replace("Z","+00:00"))
            if timedelta(0) <= failed_at-raised <= timedelta(days=14):
                candidates.append((raised, alert))
        if candidates:
            first_time, first_alert = min(candidates, key=lambda x:x[0])
            true_alerts += 1
            matched_alert_ids.add(first_alert.get("alert_id", first_alert["raised_at"]))
            lead_hours.append((failed_at-first_time).total_seconds()/3600)
    for alert in test_alerts:
        key = alert.get("alert_id", alert["raised_at"])
        if key not in matched_alert_ids:
            raised = datetime.fromisoformat(alert["raised_at"].replace("Z","+00:00"))
            has_failure_14d = any(f["asset_id"] == alert["asset_id"] and
                timedelta(0) <= datetime.fromisoformat(f["failed_at"].replace("Z","+00:00"))-raised <= timedelta(days=14)
                for f in test_failures)
            if not has_failure_14d: false_alerts += 1
    precision = true_alerts/len(test_alerts) if test_alerts else 0.0
    recall = true_alerts/len(test_failures) if test_failures else 0.0
    return {"alerts":len(test_alerts), "labelled_failures":len(test_failures),
            "true_alerts":true_alerts, "false_alarms":false_alerts,
            "precision":precision, "recall":recall,
            "median_lead_hours":median(lead_hours) if lead_hours else 0.0,
            "false_alarm_budget_per_asset_week":false_alarm_budget_per_asset_week}

def should_promote(candidate: dict, current: dict) -> bool:
    """Promote only when recall-at-budget improves at the same false-alarm rate."""
    return (candidate["false_alarm_rate"] == current["false_alarm_rate"] and
            candidate["recall_at_budget"] > current["recall_at_budget"])
