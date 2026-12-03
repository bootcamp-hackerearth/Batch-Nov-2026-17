"""Work-order business rules."""
from datetime import datetime, timedelta
from models.entities import Alert, WorkOrder
from exceptions.custom_exceptions import BusinessRuleError

DUE_HOURS = {"A": 24, "B": 72, "C": 24 * 7}

def create_work_order(alert: Alert, criticality: str, work_order_id: str,
                      technician_note: str = "", now: datetime | None = None) -> WorkOrder:
    if alert.status != "new":
        raise BusinessRuleError("Only new alerts can create a work order")
    priority = criticality.upper()
    if priority not in DUE_HOURS:
        raise BusinessRuleError(f"Unknown criticality: {criticality}")
    alert.status = "confirmed"
    current = now or datetime.now()
    return WorkOrder(work_order_id, alert.alert_id, alert.asset_id, priority,
                     current + timedelta(hours=DUE_HOURS[priority]),
                     technician_note=technician_note)

def close_work_order(work_order: WorkOrder) -> WorkOrder:
    if work_order.status == "closed":
        raise BusinessRuleError("Work order is already closed")
    work_order.status = "closed"
    return work_order
