from datetime import datetime, timezone, timedelta
from condition_monitoring.detection.health import check_sensor_health
from condition_monitoring.budget.false_alarms import apply_false_alarm_budget
from condition_monitoring.workorders.create import create_work_order

def test_silent_sensor_after_30_minutes():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    rows = [{"sensor_id":"S1","ts":(now-timedelta(minutes=31)).isoformat(),"value":4}]
    assert check_sensor_health(rows, now)[0]["type"] == "sensor_silent"

def test_false_alarm_budget_exceeded_by_third_alarm():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    alerts = [{"asset_id":"A1","status":"false_alarm","raised_at":(now-timedelta(days=i)).isoformat()} for i in range(3)]
    result = apply_false_alarm_budget("A1", alerts, now)
    assert result["exceeded"] is True
    assert result["threshold_increment"] == 0.05

def test_criticality_a_work_order_due_in_24_hours():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    alert = {"alert_id":"ALT-1","asset_id":"A1","status":"new"}
    asset = {"asset_id":"A1","criticality":"A"}
    order = create_work_order(alert, asset, now)
    due = datetime.fromisoformat(order["due_by"])
    assert due == now + timedelta(hours=24)
