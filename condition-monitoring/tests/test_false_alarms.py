from datetime import datetime, timedelta
import pytest

from budget.false_alarms import make_threshold_adjuster, count_false_alarms, threshold_for_asset


def test_threshold_adjuster_closure():
    adjust = make_threshold_adjuster(0.70)
    assert adjust() == 0.70
    assert adjust(True) == pytest.approx(0.75)


def test_false_alarm_count():
    start = datetime(2026, 1, 5)
    alerts = [
        {"asset_id": "A1", "status": "false_alarm", "raised_at": "2026-01-06T10:00:00"},
        {"asset_id": "A1", "status": "new", "raised_at": "2026-01-06T11:00:00"},
        {"asset_id": "A2", "status": "false_alarm", "raised_at": "2026-01-06T12:00:00"},
    ]
    assert count_false_alarms(alerts, "A1", datetime(2026, 1, 7)) == 1
    
def test_false_alarm_budget_raises_threshold_for_seven_days():
    now = datetime(2026, 1, 8, 12, 0)
    alerts = [
        {"asset_id": "A1", "status": "false_alarm", "raised_at": f"2026-01-0{day}T10:00:00"}
        for day in (2, 3, 4)
    ]
    threshold, expiry = threshold_for_asset(alerts, "A1", 0.70, now)
    assert threshold == pytest.approx(0.75)
    assert datetime.fromisoformat(expiry) == datetime(2026, 1, 11, 10, 0)