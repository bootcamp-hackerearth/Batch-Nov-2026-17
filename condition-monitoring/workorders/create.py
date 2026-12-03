from datetime import datetime, timedelta

from models.entities import Asset, Alert, Sensor
from ingest.readings import SensorIngestion
from ingest.health import check_sensor_health


class WorkOrder:
    def __init__(self, work_order_id, asset_id, indicator,
                 priority, due_at, trend_reference,
                 recommended_check):
        self.work_order_id = work_order_id
        self.asset_id = asset_id
        self.indicator = indicator
        self.priority = priority
        self.due_at = due_at
        self.trend_reference = trend_reference
        self.recommended_check = recommended_check

    def __str__(self):
        return (
            f"{self.work_order_id} | {self.asset_id} | "
            f"Priority: {self.priority} | Due: {self.due_at}"
        )

    def __repr__(self):
        return (
            f"WorkOrder({self.work_order_id!r}, "
            f"{self.asset_id!r})"
        )

    def __eq__(self, other):
        if not isinstance(other, WorkOrder):
            return NotImplemented

        return self.work_order_id == other.work_order_id

    def __lt__(self, other):
        if not isinstance(other, WorkOrder):
            return NotImplemented

        return self.due_at < other.due_at


def create_work_order(work_order_id, asset, alert,
                      confirmed_at, trend_reference,
                      recommended_check):

    if alert.status != "confirmed":
        raise ValueError("Alert must be confirmed")

    if asset.asset_id != alert.asset_id:
        raise ValueError("Asset and alert do not match")

    if alert.work_order_id is not None:
        raise ValueError("Work order already exists")

    deadlines = {"A": 24, "B": 72, "C": 168}

    if asset.criticality not in deadlines:
        raise ValueError("Invalid asset criticality")

    due_at = confirmed_at + timedelta(
        hours=deadlines[asset.criticality]
    )

    order = WorkOrder(
        work_order_id,
        asset.asset_id,
        alert.indicator,
        asset.criticality,
        due_at,
        trend_reference,
        recommended_check
    )

    alert.work_order_id = order.work_order_id
    return order


def demonstrate_workorders():
    print("DAY 12 - DUNDER METHODS")

    print("\nSENSOR HEALTH")

    now = datetime.fromisoformat(
        "2026-12-01T10:00:00+05:30"
    )

    ingestion = SensorIngestion(
        Sensor("S001", "A001", "vibration_rms", "mm/s")
    )

    ingestion.ingest(
        (now - timedelta(minutes=30)).isoformat(),
        5.2
    )

    print("Silent check:",
          check_sensor_health(ingestion.readings, now))

    for minutes in range(60, -1, -1):
        ingestion.ingest(
            (now - timedelta(minutes=minutes)).isoformat(),
            5.2
        )

    print("Stuck check:",
          check_sensor_health(ingestion.readings, now))

    print("\nWORK ORDER GENERATION")

    orders = []

    for asset_id, criticality in [
        ("A003", "C"), ("A001", "A"), ("A002", "B")
    ]:
        asset = Asset(
            asset_id, "Pump", "II",
            criticality, "2025-01-15"
        )

        alert = Alert(
            f"ALT-{asset_id}", asset_id,
            "threshold", "vibration_rms",
            now.isoformat(), status="confirmed"
        )

        order = create_work_order(
            f"WO-{asset_id}",
            asset,
            alert,
            now,
            f"trend/{asset_id}",
            "Inspect bearing and lubrication"
        )

        orders.append(order)

    print("\nSORTED WORK ORDERS")

    for order in sorted(orders):
        print(order)

    print("\nOBJECT REPRESENTATION")
    print(repr(orders[0]))

    print("\nOBJECT COMPARISON")
    print("Same order:", orders[0] == orders[0])
    print("Different orders:", orders[0] == orders[1])

    print("\nMAINTENANCE DETAILS")
    print("Trend reference:", orders[0].trend_reference)
    print("Recommended check:", orders[0].recommended_check)


if __name__ == "__main__":
    demonstrate_workorders()