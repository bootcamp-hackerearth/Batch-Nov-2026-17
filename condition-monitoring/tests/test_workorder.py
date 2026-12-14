from datetime import datetime, timedelta
import pytest

from workorders.create import create_work_order


@pytest.mark.parametrize("criticality,hours", [("A", 24), ("B", 72), ("C", 168)])
def test_work_order_due_time(criticality, hours):
    created = datetime(2026, 1, 1, 10, 0)
    alert = {"alert_id": "AL1", "asset_id": "A1", "indicator": "temperature"}
    asset = {"asset_id": "A1", "name": "Motor", "criticality": criticality}
    order = create_work_order(alert, asset, created)
    due = datetime.fromisoformat(order["due_by"])
    assert due == created + timedelta(hours=hours)