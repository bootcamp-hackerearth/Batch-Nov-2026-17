from datetime import timedelta

import pytest

from budget.false_alarms import (count_false_alarms, create_review_task,
                                 current_threshold, is_over_budget,
                                 threshold_raised_until)
from models.entities import Alert
from tests.helpers import T0


def false_alarm(n, hours, asset_id="A001", status="false_alarm"):
    when = (T0 + timedelta(hours=hours)).isoformat()
    return Alert(f"ALT{n}", asset_id, "anomaly", "anomaly_score", when, status=status)


@pytest.mark.parametrize("count, over", [(0, False), (2, False), (3, True)])
def test_budget_is_at_most_two(count, over):
    assert is_over_budget(count) is over


def test_only_false_alarms_of_this_asset_in_the_last_week_count():
    alerts = [
        false_alarm(1, 1), false_alarm(2, 2),
        false_alarm(3, 3, asset_id="A002"),                 # other asset
        false_alarm(4, 4, status="confirmed"),              # not a false alarm
        false_alarm(5, -24 * 8),                            # older than 7 days
    ]
    assert count_false_alarms(alerts, "A001", T0 + timedelta(hours=5)) == 2


def test_two_false_alarms_keep_the_threshold():
    """T-06 false alarm budget: 2 is still within budget."""
    alerts = [false_alarm(1, 1), false_alarm(2, 2)]
    assert current_threshold(alerts, "A001", T0 + timedelta(hours=3)) == 0.70
    assert create_review_task(alerts, "A001", T0 + timedelta(hours=3)) is None


def test_third_false_alarm_raises_threshold_for_seven_days():
    """T-06: 3 in a week -> +0.05 for 7 days, then back to normal."""
    alerts = [false_alarm(1, 1), false_alarm(2, 2), false_alarm(3, 3)]
    exceeded_at = T0 + timedelta(hours=3)

    assert current_threshold(alerts, "A001", exceeded_at) == 0.75
    assert current_threshold(alerts, "A001", exceeded_at + timedelta(days=6, hours=23)) == 0.75
    assert current_threshold(alerts, "A001", exceeded_at + timedelta(days=7)) == 0.70
    assert threshold_raised_until(alerts, "A001") == exceeded_at + timedelta(days=7)


def test_other_assets_are_not_affected():
    alerts = [false_alarm(1, 1), false_alarm(2, 2), false_alarm(3, 3)]
    assert current_threshold(alerts, "A002", T0 + timedelta(hours=4)) == 0.70


def test_review_task_is_created_when_limit_exceeded():
    alerts = [false_alarm(1, 1), false_alarm(2, 2), false_alarm(3, 3)]
    task = create_review_task(alerts, "A001", T0 + timedelta(hours=4))
    assert task["task"] == "review_false_alarms"
    assert task["asset_id"] == "A001" and task["false_alarms_last_7_days"] == 3
