"""Alert review and exactly-once work-order creation (F-04/F-05)."""
from datetime import datetime, timedelta
from .extensions import db
from .models import Alert, Asset, WorkOrder


def confirm_alert(alert_id):
    alert = db.session.get(Alert, alert_id)
    if alert is None:
        return None, "alert_not_found"
    if alert.status != "open":
        return None, "alert_not_open"
    if WorkOrder.query.filter_by(alert_id=alert_id).first():
        return None, "work_order_exists"
    asset = db.session.get(Asset, alert.asset_id)
    if asset is None:
        return None, "asset_not_found"
    hours, priority = {"A": (24, "P1"), "B": (72, "P2"), "C": (168, "P3")}.get(asset.criticality, (168, "P3"))
    now = datetime.utcnow()
    try:
        order = WorkOrder(
            alert_id=alert.alert_id, asset_id=asset.asset_id,
            priority=priority, created_at=now,
            due_by=now + timedelta(hours=hours), status="open"
        )
        db.session.add(order)
        db.session.flush()
        alert.work_order_id = order.work_order_id
        alert.status = "confirmed"
        db.session.commit()
        return order, None
    except Exception:
        db.session.rollback()
        raise


def false_alarm(alert_id, reason):
    alert = db.session.get(Alert, alert_id)
    if alert is None or alert.status != "open" or not isinstance(reason, str) or not reason.strip():
        return False
    alert.status = "false_alarm"
    alert.false_alarm_reason = reason.strip()[:200]
    db.session.commit()
    return True
