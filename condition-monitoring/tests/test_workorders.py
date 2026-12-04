from datetime import timedelta
import pytest

from workorders.create import (
    WorkOrder,
    create_work_order,
    demonstrate_workorders
)


@pytest.mark.parametrize(
    "priority,hours",
    [
        ("A", 24),
        ("B", 72),
        ("C", 168)
    ]
)
def test_work_order_deadline(asset, alert, now, priority, hours):
    asset.criticality = priority

    order = create_work_order(
        "WO001", asset, alert,
        now, "trend/A001", "Inspect bearing"
    )

    assert order.priority == priority
    assert order.due_at == now + timedelta(hours=hours)
    assert alert.work_order_id == "WO001"
    assert order.indicator == alert.indicator


def test_unconfirmed_alert(asset, alert, now):
    alert.status = "new"

    with pytest.raises(ValueError):
        create_work_order(
            "WO001", asset, alert,
            now, "trend/A001", "Inspect bearing"
        )


def test_duplicate_work_order(asset, alert, now):
    alert.work_order_id = "WO001"

    with pytest.raises(ValueError):
        create_work_order(
            "WO002", asset, alert,
            now, "trend/A001", "Inspect bearing"
        )


def test_asset_mismatch(asset, alert, now):
    alert.asset_id = "A999"

    with pytest.raises(ValueError):
        create_work_order(
            "WO001", asset, alert,
            now, "trend/A001", "Inspect bearing"
        )


def test_invalid_criticality(asset, alert, now):
    asset.criticality = "D"

    with pytest.raises(ValueError):
        create_work_order(
            "WO001", asset, alert,
            now, "trend/A001", "Inspect bearing"
        )


def test_dunder_methods(now):
    first = WorkOrder(
        "WO001", "A001", "temperature",
        "A", now, "trend/A001", "Inspect"
    )

    second = WorkOrder(
        "WO002", "A002", "temperature",
        "B", now + timedelta(days=1),
        "trend/A002", "Inspect"
    )

    assert first == first
    assert first != second
    assert first != "WO001"
    assert first < second

    assert sorted([second, first]) == [
        first, second
    ]

    assert "WO001" in str(first)
    assert "WorkOrder" in repr(first)


def test_workorder_demo(capsys):
    demonstrate_workorders()

    output = capsys.readouterr().out

    assert "sensor_silent" in output
    assert "sensor_stuck" in output
    assert "SORTED WORK ORDERS" in output
