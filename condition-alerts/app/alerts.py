from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select

from .errors import APIError
from .logic import order_terms
from .models import Alert, Asset, WorkOrder, db


def lock_open(alert_id: int) -> tuple[Alert, Asset]:
    """Lock an open alert for review and reject repeated reviews."""
    aid = db.session.scalar(select(Alert.asset_id).where(Alert.alert_id == alert_id))
    if aid is None:
        raise APIError(404, "Unknown alert")

    asset = db.session.scalar(
        select(Asset).where(Asset.asset_id == aid).with_for_update()
    )
    alert = db.session.scalar(
        select(Alert)
        .where(Alert.alert_id == alert_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if alert is None or asset is None:
        raise APIError(404, "Unknown alert")
    if alert.status != "open":
        raise APIError(409, "Alert has already been reviewed")
    return alert, asset


def confirm(alert_id: int, now: datetime | None = None) -> dict[str, Any]:
    """Create the order and confirm the alert in a single transaction."""
    alert, asset = lock_open(alert_id)
    now = now or datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    priority, due = order_terms(asset.criticality, now)
    order = WorkOrder(
        alert=alert,
        asset=asset,
        priority=priority,
        created_at=now,
        due_by=due,
        status="open",
    )
    db.session.add(order)
    db.session.flush()
    alert.status = "confirmed"
    alert.work_order_id = order.work_order_id
    result = {"work_order_id": order.work_order_id, "priority": priority, "due_by": due}
    db.session.commit()
    return result


def reject(alert_id: int, reason: str) -> dict[str, str]:
    """Record a final false-alarm review without creating an order."""
    alert, _ = lock_open(alert_id)
    alert.status = "false_alarm"
    alert.false_alarm_reason = reason
    db.session.commit()
    return {"status": "false_alarm"}
