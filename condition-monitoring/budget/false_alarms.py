"""False alarm budget and temporary threshold adjustment."""

from datetime import datetime, timedelta
from config import FALSE_ALARM_BUDGET_WEEK


def make_threshold_adjuster(base_threshold: float):
    """Closure that remembers a threshold and can raise it by 0.05."""
    threshold = base_threshold

    def adjust(raise_threshold: bool = False) -> float:
        nonlocal threshold
        if raise_threshold:
            threshold = min(1.0, threshold + 0.05)
        return threshold

    return adjust


def count_false_alarms(alerts: list[dict], asset_id: str, now: datetime) -> int:
    """Count false alarms for one asset in the previous seven days."""
    week_start = now - timedelta(days=7)
    return sum(
        1 for alert in alerts
        if alert.get("asset_id") == asset_id
        and alert.get("status") == "false_alarm"
        and week_start <= datetime.fromisoformat(alert["raised_at"]) <= now
    )


def threshold_for_asset(alerts: list[dict], asset_id: str, base_threshold: float,
                        now: datetime) -> tuple[float, str | None]:
    """Return adjusted threshold and its expiry when the weekly budget is exceeded."""
    count = count_false_alarms(alerts, asset_id, now)
    adjuster = make_threshold_adjuster(base_threshold)
    if count > FALSE_ALARM_BUDGET_WEEK:
        return adjuster(True), (now + timedelta(days=7)).isoformat()
    return adjuster(), None
