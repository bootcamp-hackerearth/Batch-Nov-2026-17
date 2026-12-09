from datetime import datetime, timezone, timedelta
from condition_monitoring.workorders.create import create_work_order
from condition_monitoring.budget.false_alarms import apply_false_alarm_budget
import pytest

def test_work_order_due_times_for_b_and_c():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    for priority, hours in (("B",72),("C",168)):
        alert={"alert_id":"ALT","asset_id":"A","status":"new"}
        asset={"asset_id":"A","criticality":priority}
        order=create_work_order(alert,asset,now)
        assert datetime.fromisoformat(order["due_by"]) == now+timedelta(hours=hours)

def test_cannot_create_work_order_from_false_alarm():
    with pytest.raises(ValueError):
        create_work_order({"alert_id":"A","status":"false_alarm"},
                          {"asset_id":"M","criticality":"A"})

def test_false_alarm_budget_counts_only_last_seven_days():
    now=datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    alerts=[
      {"asset_id":"A","status":"false_alarm","raised_at":(now-timedelta(days=8)).isoformat()},
      {"asset_id":"A","status":"false_alarm","raised_at":(now-timedelta(days=1)).isoformat()},
    ]
    result=apply_false_alarm_budget("A",alerts,now)
    assert result["false_alarms_last_7_days"] == 1
    assert not result["exceeded"]
