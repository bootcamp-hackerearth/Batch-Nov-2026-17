"""F-07 Corrective maintenance work order creation from a confirmed alert."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from entities import Alert


def _utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def create_corrective_work_order(
    alert: Alert,
    created_at: Optional[datetime] = None,
) -> Optional[dict]:
    """Create an in-memory corrective maintenance work order if alert is confirmed."""
    if alert.status != "confirmed":
        return None

    created_ts = _utc(created_at) if created_at is not None else _utc(alert.raised_at)
    work_order_id = alert.work_order_id or f"WO-{uuid.uuid4().hex[:8].upper()}"
    alert.work_order_id = work_order_id

    return {
        "work_order_id": work_order_id,
        "work_order_type": "corrective_maintenance",
        "status": "open",
        "alert_id": alert.alert_id,
        "asset_id": alert.asset_id,
        "indicator": alert.indicator,
        "created_at": created_ts,
    }