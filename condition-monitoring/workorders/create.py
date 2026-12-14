"""Create corrective maintenance work orders from confirmed alerts."""

from datetime import datetime, timedelta
from uuid import uuid4
from models.entities import MaintenanceWorkOrder

DUE_HOURS = {"A": 24, "B": 72, "C": 24 * 7}


def create_work_order(alert: dict, asset: dict, created_at: datetime | None = None) -> dict:
    created_at = created_at or datetime.now()
    criticality = asset.get("criticality", "C")
    due_by = created_at + timedelta(hours=DUE_HOURS.get(criticality, 24 * 7))
    order = MaintenanceWorkOrder(
        work_order_id=f"WO-{uuid4().hex[:8].upper()}",
        alert_id=alert["alert_id"],
        asset_id=alert["asset_id"],
        description=f"Inspect {alert.get('indicator', 'machine condition')} on {asset.get('name', alert['asset_id'])}",
        created_at=created_at.isoformat(),
        due_by=due_by.isoformat(),
    )
    return {
        "work_order_id": order.work_order_id,
        "alert_id": order.alert_id,
        "asset_id": order.asset_id,
        "description": order.description,
        "indicator": alert.get("indicator"),
        "trend_chart_ref": f"windows/{alert['asset_id']}",
        "recommended_check": order.description,
        "created_at": order.created_at,
        "due_by": order.due_by,
        "status": order.status,
        "technician_note": order.technician_note,
    }
