"""Alert review and work orders (F-04, F-05, R-06)."""
from datetime import datetime, timedelta, timezone

from app.errors import ApiError
from app.extensions import db
from app.models import Alert, Asset, WorkOrder

ALERT_STATUSES = ("open", "confirmed", "false_alarm")

# criticality -> (priority, hours until due)
WORK_ORDER_RULES = {"A": ("P1", 24), "B": ("P2", 72), "C": ("P3", 168)}


def list_alerts(status=None):
    if status is not None and status not in ALERT_STATUSES:
        raise ApiError(400, "invalid_input", f"status must be one of {', '.join(ALERT_STATUSES)}")
    query = Alert.query
    if status:
        query = query.filter_by(status=status)
    return query.order_by(Alert.raised_at.desc(), Alert.alert_id).all()


def _get_alert(alert_id):
    alert = db.session.get(Alert, alert_id)
    if alert is None:
        raise ApiError(404, "not_found", f"Alert {alert_id} does not exist")
    return alert


def confirm_alert(alert_id, now=None):
    """Confirm an open alert and create its one work order. `now` is only given by tests."""
    alert = _get_alert(alert_id)
    if alert.status != "open":
        raise ApiError(409, "conflict", f"Alert {alert_id} is already {alert.status}")

    now = now or datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    asset = db.session.get(Asset, alert.asset_id)
    priority, hours = WORK_ORDER_RULES[asset.criticality]

    work_order = WorkOrder(alert_id=alert.alert_id, asset_id=asset.asset_id, priority=priority,
                           created_at=now, due_by=now + timedelta(hours=hours), status="open")
    db.session.add(work_order)
    db.session.flush()                      # gives the work order its id
    alert.status = "confirmed"
    alert.work_order_id = work_order.work_order_id
    db.session.commit()
    return work_order


def mark_false_alarm(alert_id, reason):
    alert = _get_alert(alert_id)
    reason = (reason or "").strip() if isinstance(reason, str) else ""
    if not reason:
        raise ApiError(422, "unprocessable", "A reason is required to mark a false alarm")
    if alert.status != "open":
        raise ApiError(409, "conflict", f"Alert {alert_id} is already {alert.status}")
    alert.status = "false_alarm"
    alert.false_alarm_reason = reason[:200]
    db.session.commit()
    return alert
