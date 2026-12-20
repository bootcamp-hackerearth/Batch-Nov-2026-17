"""Alert review and work orders (F-04, F-05, R-06)."""
from datetime import datetime, timedelta, timezone

from .models import Alert, Asset, WorkOrder

PRIORITY = {"A": ("P1", 24), "B": ("P2", 72), "C": ("P3", 168)}


class AlertError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _open_alert(db, alert_id):
    alert = db.get(Alert, alert_id, with_for_update=True)
    if not alert:
        raise AlertError(404, "unknown alert")
    if alert.status != "open":
        raise AlertError(409, f"alert is already {alert.status}")
    return alert


def confirm(db, alert_id, now=None):
    alert = _open_alert(db, alert_id)
    priority, hours = PRIORITY[db.get(Asset, alert.asset_id).criticality]
    # The columns are naive DATETIMEs that hold UTC, whatever the server's local time zone is.
    now = now or datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
    order = WorkOrder(alert_id=alert.alert_id, asset_id=alert.asset_id, priority=priority,
                      created_at=now, due_by=now + timedelta(hours=hours), status="open")
    db.add(order)
    db.flush()
    alert.status, alert.work_order_id = "confirmed", order.work_order_id
    db.commit()
    return order


def false_alarm(db, alert_id, reason):
    if not isinstance(reason, str):
        raise AlertError(422, "reason must be a string")
    reason = reason.strip()
    if not reason or len(reason) > 200:
        raise AlertError(422, "reason must be 1 to 200 characters")
    alert = _open_alert(db, alert_id)
    alert.status, alert.false_alarm_reason = "false_alarm", reason
    db.commit()
