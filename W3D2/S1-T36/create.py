"""F-07/R-06: create corrective work orders from confirmed alerts."""
from datetime import datetime, timedelta, timezone
from uuid import uuid4

DUE_HOURS = {"A":24, "B":72, "C":24*7}

def create_work_order(alert: dict, asset: dict, now: datetime | None = None,
                      technician_note: str = "") -> dict:
    if alert.get("status") != "new":
        raise ValueError("Only a new alert can be confirmed into a work order")
    current = now or datetime.now(timezone.utc)
    priority = asset["criticality"]
    due = current + timedelta(hours=DUE_HOURS[priority])
    return {"work_order_id":str(uuid4()), "alert_id":alert["alert_id"],
            "asset_id":asset["asset_id"], "priority":priority,
            "created_at":current.isoformat(), "due_by":due.isoformat(),
            "status":"open", "technician_note":technician_note}
