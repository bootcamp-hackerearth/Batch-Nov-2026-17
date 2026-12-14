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
        and week_start <= datetime.fromisoformat(alert.get("reviewed_at", alert["raised_at"])) <= now
    )


def threshold_for_asset(alerts: list[dict], asset_id: str, base_threshold: float,
                        now: datetime) -> tuple[float, str | None]:
    """Return adjusted threshold and its expiry when the weekly budget is exceeded."""
    stamps = sorted(datetime.fromisoformat(a.get("reviewed_at", a["raised_at"]))
                    for a in alerts if a.get("asset_id") == asset_id
                    and a.get("status") == "false_alarm"
                    and datetime.fromisoformat(a.get("reviewed_at", a["raised_at"])) <= now)
    expiry = None
    for i, stamp in enumerate(stamps):
        if expiry is not None and stamp < expiry:
            continue
        count = sum(stamp - timedelta(days=7) <= t <= stamp for t in stamps[:i+1])
        if count > FALSE_ALARM_BUDGET_WEEK:
            expiry = stamp + timedelta(days=7)
    if expiry is not None and now < expiry:
        return min(1.0, base_threshold + 0.05), expiry.isoformat()
    return base_threshold, None
