"""F-07 / R-06 Corrective maintenance work order creation and criticality due windows."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from entities import Alert

DUE_WINDOWS: dict[str, timedelta] = {
    "A": timedelta(hours=24),
    "B": timedelta(hours=72),
    "C": timedelta(days=7),
}

RECOMMENDED_CHECKS: dict[str, str] = {
    "vibration_rms": "Inspect bearing and shaft alignment; check lubrication.",
    "temperature": "Check cooling, lubrication and bearing wear.",
    "anomaly_score": "Full condition inspection; compare to healthy baseline.",
}
DEFAULT_RECOMMENDED_CHECK = "Inspect the sensor and cabling."


def recommended_check(indicator: str) -> str:
    """Recommended first check for the indicator that raised the alert."""
    return RECOMMENDED_CHECKS.get(indicator, DEFAULT_RECOMMENDED_CHECK)


def trend_chart_ref(alert: Alert) -> str:
    """Reference to the trend chart: trend/<asset>/<indicator>/<UTC time>."""
    stamp = _utc(alert.raised_at).strftime("%Y-%m-%dT%H:%M")
    return f"trend/{alert.asset_id}/{alert.indicator}/{stamp}"

def _utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def compute_due_by(created_at: datetime, criticality: str) -> datetime:
    """Return due timestamp for asset criticality A (24h), B (72h), or C (7d)."""
    key = criticality.strip().upper()
    if key not in DUE_WINDOWS:
        raise ValueError(f"unknown asset criticality: {criticality!r}")
    return _utc(created_at) + DUE_WINDOWS[key]


def create_corrective_work_order(
    alert: Alert,
    criticality: str = "B",
    created_at: Optional[datetime] = None,
) -> Optional[dict]:
    """Create an in-memory corrective maintenance work order if alert is confirmed."""
    if alert.status != "confirmed":
        return None

    created_ts = _utc(created_at) if created_at is not None else _utc(alert.raised_at)
    crit = criticality.strip().upper()
    due_by = compute_due_by(created_ts, crit)
    work_order_id = alert.work_order_id or f"WO-{uuid.uuid4().hex[:8].upper()}"
    alert.work_order_id = work_order_id

    return {
        "work_order_id": work_order_id,
        "work_order_type": "corrective_maintenance",
        "status": "open",
        "alert_id": alert.alert_id,
        "asset_id": alert.asset_id,
        "indicator": alert.indicator,
        "criticality": crit,
        "created_at": created_ts,
        "due_by": due_by,
        "recommended_check": recommended_check(alert.indicator),
        "trend_chart_ref": trend_chart_ref(alert),
    }