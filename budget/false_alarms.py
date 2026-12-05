"""F-05 False alarm budget and R-05.

Each asset may have at most 2 alerts per week that end as false_alarm.
Above that, the anomaly threshold goes up by 0.05 for the next 7 days and a
review task is created.

Note: the alert table has no 'closed_at' column, so raised_at is used as the
time of a false alarm.
"""
from datetime import timedelta

import config
from timeutils import to_datetime

THRESHOLD_BUMP = 0.05
WINDOW_DAYS = 7


def _false_alarm_times(alerts, asset_id):
    return sorted(
        to_datetime(alert.raised_at)
        for alert in alerts
        if alert.asset_id == asset_id and alert.status == "false_alarm"
    )


def count_false_alarms(alerts, asset_id, now, days=WINDOW_DAYS):
    """False alarms of the asset in the last 7 days (up to and including now)."""
    now = to_datetime(now)
    since = now - timedelta(days=days)
    return sum(1 for moment in _false_alarm_times(alerts, asset_id)
               if since < moment <= now)


def is_over_budget(count, budget=None):
    if budget is None:
        budget = config.FALSE_ALARM_BUDGET_WEEK
    return count > budget


def threshold_raised_until(alerts, asset_id, budget=None):
    """End of the latest 7-day raise, or None if the budget was never exceeded."""
    times = _false_alarm_times(alerts, asset_id)
    raised_until = None

    for moment in times:
        in_week = [t for t in times
                   if moment - timedelta(days=WINDOW_DAYS) < t <= moment]
        if is_over_budget(len(in_week), budget):
            end = moment + timedelta(days=WINDOW_DAYS)
            if raised_until is None or end > raised_until:
                raised_until = end

    return raised_until


def current_threshold(alerts, asset_id, now, base=None, budget=None):
    """Anomaly threshold for the asset right now (0.70, or 0.75 while raised)."""
    if base is None:
        base = config.ANOMALY_SCORE

    raised_until = threshold_raised_until(alerts, asset_id, budget)
    if raised_until is not None and to_datetime(now) < raised_until:
        return round(base + THRESHOLD_BUMP, 2)
    return base


def create_review_task(alerts, asset_id, now, budget=None):
    """Review task when the weekly limit is exceeded, otherwise None."""
    count = count_false_alarms(alerts, asset_id, now)
    if not is_over_budget(count, budget):
        return None

    return {
        "task": "review_false_alarms",
        "asset_id": asset_id,
        "created_at": to_datetime(now).isoformat(),
        "false_alarms_last_7_days": count,
    }
