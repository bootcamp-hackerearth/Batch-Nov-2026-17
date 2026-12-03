from datetime import timedelta
from config import FALSE_ALARM_BUDGET_WEEK


def check_false_alarm_budget(asset_id, false_alarm_count, reviewed_at):
    if false_alarm_count < 0:
        raise ValueError("False alarm count cannot be negative")

    exceeded = false_alarm_count > FALSE_ALARM_BUDGET_WEEK

    return {
        "threshold_increase": 0.05 if exceeded else 0.0,
        "expires_at": reviewed_at + timedelta(days=7)
        if exceeded else None,
        "review_task": {
            "asset_id": asset_id,
            "reason": "Weekly false alarm budget exceeded"
        } if exceeded else None
    }
