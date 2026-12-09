from datetime import datetime, timezone, timedelta
from condition_monitoring.detection.health import check_sensor_health
from condition_monitoring.budget.false_alarms import apply_false_alarm_budget
from condition_monitoring.workorders.create import create_work_order

def test_silent_sensor_after_30_minutes():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    readings = [{"sensor_id":"S-1","ts":(now-timedelta(minutes=31)).isoformat(),"value":4}]
    assert check_sensor_health(readings, now)[0]["type"] == "sensor_silent"

def test_work_order_due_for_criticality_a():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    alert={"alert_id":"ALT-1","asset_id":"M-1","status":"new"}
    asset={"asset_id":"M-1","criticality":"A"}
    order=create_work_order(alert,asset,now)
    assert datetime.fromisoformat(order["due_by"]) == now+timedelta(hours=24)
