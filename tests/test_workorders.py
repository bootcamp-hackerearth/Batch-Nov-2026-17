from datetime import timedelta

import pytest

from errors import AlertStateError, InvalidCriticalityError
from models.entities import Alert
from workorders.create import (confirm_alert, create_work_order, due_time,
                               mark_false_alarm)
from tests.helpers import T0, make_asset


def new_alert(indicator="vibration_rms"):
    return Alert("ALT001", "A001", "threshold", indicator, T0.isoformat())


@pytest.mark.parametrize("criticality, hours", [("A", 24), ("B", 72), ("C", 168), (" b ", 72)])
def test_due_time_by_criticality(criticality, hours):
    """T-04 work order due time (R-06)."""
    assert due_time(criticality, T0) == T0 + timedelta(hours=hours)


def test_invalid_criticality():
    with pytest.raises(InvalidCriticalityError):
        due_time("D", T0)


def test_confirming_an_alert_creates_a_corrective_work_order():
    alert, asset = new_alert(), make_asset(criticality="A")
    work_order = confirm_alert(alert, asset, "engineer1", T0)

    assert alert.status == "confirmed" and alert.reviewed_by == "engineer1"
    assert alert.work_order_id == work_order.work_order_id
    assert work_order.work_type == "corrective"
    assert work_order.asset_id == "A001" and work_order.indicator == "vibration_rms"
    assert work_order.due_at == (T0 + timedelta(hours=24)).isoformat()
    assert work_order.trend_chart_ref and work_order.recommended_check


def test_unconfirmed_alert_cannot_create_a_work_order():
    with pytest.raises(AlertStateError):
        create_work_order(new_alert(), make_asset(), T0)


def test_second_confirmation_is_a_conflict():
    alert, asset = new_alert(), make_asset()
    confirm_alert(alert, asset, "engineer1", T0)
    with pytest.raises(AlertStateError):
        confirm_alert(alert, asset, "engineer2", T0)


def test_false_alarm_only_from_new():
    alert = new_alert()
    mark_false_alarm(alert, "engineer1")
    assert alert.status == "false_alarm"
    with pytest.raises(AlertStateError):
        mark_false_alarm(alert, "engineer1")
