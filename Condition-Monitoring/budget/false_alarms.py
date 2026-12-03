"""False-alarm budget tracking and temporary threshold adjustment."""
from datetime import datetime, timedelta
from typing import Iterable
from config import SETTINGS
from models.entities import Alert

def false_alarms_in_last_week(alerts: Iterable[Alert], asset_id: str,
                              now: datetime | None = None) -> int:
    current = now or datetime.now()
    cutoff = current - timedelta(days=7)
    return sum(1 for alert in alerts
               if alert.asset_id == asset_id and alert.status == "false_alarm"
               and alert.created_at >= cutoff)

def adjusted_threshold(base_threshold: float, false_alarm_count: int) -> float:
    if false_alarm_count > SETTINGS.false_alarm_budget_week:
        return round(base_threshold + 0.05, 2)
    return base_threshold
