"""F-05 / R-05 False alarm budget: 2/week per asset; above that, threshold +0.05 for 7 days."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable

from config import ANOMALY_SCORE, FALSE_ALARM_BUDGET_WEEK
from entities import Alert

THRESHOLD_BUMP = 0.05
BUMP_WINDOW = timedelta(days=7)


def _utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def count_weekly_false_alarms(
    alerts: Iterable[Alert],
    asset_id: str,
    as_of: datetime,
    window_days: int = 7,
) -> int:
    """Count false_alarm alerts for asset_id in (as_of - 7 days, as_of]."""
    ref_ts = _utc(as_of)
    start_ts = ref_ts - timedelta(days=window_days)
    return sum(
        1
        for alert in alerts
        if alert.asset_id == asset_id
        and alert.status == "false_alarm"
        and start_ts < _utc(alert.raised_at) <= ref_ts
    )


def has_reached_false_alarm_budget(
    alerts: Iterable[Alert],
    asset_id: str,
    as_of: datetime,
    budget: int = FALSE_ALARM_BUDGET_WEEK,
    window_days: int = 7,
) -> bool:
    """Return True if asset_id already has at least `budget` false_alarm alerts in the window."""
    return count_weekly_false_alarms(alerts, asset_id, as_of, window_days) >= budget


def effective_anomaly_threshold(
    alerts: Iterable[Alert],
    asset_id: str,
    as_of: datetime,
    base_threshold: float = ANOMALY_SCORE,
    budget: int = FALSE_ALARM_BUDGET_WEEK,
    bump: float = THRESHOLD_BUMP,
) -> float:
    """Return base_threshold + bump if asset has more than `budget` false alarms in the past 7 days."""
    count = count_weekly_false_alarms(alerts, asset_id, as_of, window_days=7)
    if count > budget:
        return round(base_threshold + bump, 10)
    return float(base_threshold)