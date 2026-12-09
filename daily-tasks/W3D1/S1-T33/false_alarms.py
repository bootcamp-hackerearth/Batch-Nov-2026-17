"""F-05/R-05: per-asset rolling seven-day false-alarm budget and anomaly-threshold tuning."""
from datetime import datetime, timedelta, timezone
from ..config import FALSE_ALARM_BUDGET_WEEK

def apply_false_alarm_budget(asset_id: str, alerts: list[dict],
                             now: datetime | None = None) -> dict:
    current = now or datetime.now(timezone.utc)
    since = current - timedelta(days=7)
    false_count = 0
    for alert in alerts:
        if alert.get("asset_id") != asset_id or alert.get("status") != "false_alarm":
            continue
        raised = datetime.fromisoformat(alert["raised_at"].replace("Z","+00:00"))
        if since <= raised <= current:
            false_count += 1
    exceeded = false_count > FALSE_ALARM_BUDGET_WEEK
    return {"asset_id":asset_id, "false_alarms_last_7_days":false_count,
            "budget":FALSE_ALARM_BUDGET_WEEK, "exceeded":exceeded,
            "threshold_increment": 0.05 if exceeded else 0.0,  # applied to ANOMALY_SCORE
            "valid_for_days":7 if exceeded else 0,
            "review_required":exceeded}
