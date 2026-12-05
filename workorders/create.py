"""F-07 Work order and R-06 due time (A 24 h, B 72 h, C 7 days)."""
from datetime import timedelta

from errors import AlertStateError, InvalidCriticalityError
from timeutils import to_datetime

DUE_HOURS = {"A": 24, "B": 72, "C": 7 * 24}

RECOMMENDED_CHECK = {
    "vibration_rms": "Inspect bearings; check alignment, balance and lubrication.",
    "temperature": "Check bearing lubrication, cooling and motor load.",
    "current": "Check motor winding, load and supply.",
    "anomaly_score": "Review the trend and run a vibration analysis.",
}
DEFAULT_CHECK = "Inspect the machine and the sensor."


def due_time(criticality, created_at):
    """R-06: due date by asset criticality."""
    key = criticality.strip().upper()
    if key not in DUE_HOURS:
        raise InvalidCriticalityError(f"Criticality must be A, B or C, got {criticality!r}")
    return to_datetime(created_at) + timedelta(hours=DUE_HOURS[key])


class WorkOrder:
    def __init__(self, work_order_id, asset_id, alert_id, indicator,
                 due_at, trend_chart_ref, recommended_check,
                 created_at, work_type="corrective"):
        self.work_order_id = work_order_id
        self.asset_id = asset_id
        self.alert_id = alert_id
        self.indicator = indicator
        self.due_at = due_at
        self.trend_chart_ref = trend_chart_ref
        self.recommended_check = recommended_check
        self.created_at = created_at
        self.work_type = work_type


def create_work_order(alert, asset, created_at):
    """A CONFIRMED alert creates one corrective work order."""
    if alert.status != "confirmed":
        raise AlertStateError(f"Alert {alert.alert_id} is {alert.status}, not confirmed")
    if alert.work_order_id is not None:
        raise AlertStateError(f"Alert {alert.alert_id} already has a work order")

    created = to_datetime(created_at)
    return WorkOrder(
        work_order_id=f"WO-{alert.alert_id}",
        asset_id=alert.asset_id,
        alert_id=alert.alert_id,
        indicator=alert.indicator,
        due_at=due_time(asset.criticality, created).isoformat(),
        trend_chart_ref=f"/charts/{alert.asset_id}/{alert.indicator}?to={alert.raised_at}",
        recommended_check=RECOMMENDED_CHECK.get(alert.indicator, DEFAULT_CHECK),
        created_at=created.isoformat(),
    )


def confirm_alert(alert, asset, reviewer, now):
    """new -> confirmed, then create the work order (API would answer 409 otherwise)."""
    if alert.status != "new":
        raise AlertStateError(f"Alert {alert.alert_id} is {alert.status}, not new")

    alert.status = "confirmed"
    alert.reviewed_by = reviewer
    work_order = create_work_order(alert, asset, now)
    alert.work_order_id = work_order.work_order_id
    return work_order


def mark_false_alarm(alert, reviewer):
    """new -> false_alarm (counts against the weekly false alarm budget)."""
    if alert.status != "new":
        raise AlertStateError(f"Alert {alert.alert_id} is {alert.status}, not new")

    alert.status = "false_alarm"
    alert.reviewed_by = reviewer
    return alert
