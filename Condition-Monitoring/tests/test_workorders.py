import pytest
from datetime import datetime
from models.entities import Alert
from workorders.service import create_work_order
from exceptions.custom_exceptions import BusinessRuleError

def test_priority_a_due_within_24_hours():
    alert = Alert("ALT-1", "M1", "vibration_rms", "High vibration")
    now = datetime(2026, 1, 1, 10, 0)
    order = create_work_order(alert, "A", "WO-1", now=now)
    assert (order.due_at - now).total_seconds() == 24 * 3600

def test_confirmed_alert_cannot_create_second_order():
    alert = Alert("ALT-1", "M1", "vibration_rms", "High vibration", status="confirmed")
    with pytest.raises(BusinessRuleError):
        create_work_order(alert, "A", "WO-2")
