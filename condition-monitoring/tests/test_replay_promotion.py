from datetime import datetime, timedelta

from detection.replay import replay
from evaluation.metrics import promotion_allowed, sweep_thresholds
from models.entities import WindowFeature


def test_recovery_and_repeat_replay():
    start = datetime(2026, 1, 1)
    features = [WindowFeature('A', (start + timedelta(minutes=10 * i)).isoformat(), v, v, 0, 40, 0, 2)
                for i, v in enumerate([8] * 3 + [2] * 145 + [8] * 3)]
    asset = {'asset_id': 'A', 'class': 'II'}
    alerts = []
    replay(features, asset, alerts, lambda _: .7)
    assert len(alerts) == 4
    assert sum(a['status'] == 'auto_closed' for a in alerts) == 2
    replay(features, asset, alerts, lambda _: .7)
    assert len(alerts) == 4
    result = sweep_thresholds({'A': features}, [asset],
                              [{'asset_id': 'A', 'failed_at': (start + timedelta(days=2)).isoformat()}],
                              [.7, 1], start, start + timedelta(days=3))
    assert result['recall_at_budget'] == 1


def test_promotion_compares_recall_at_the_same_false_alarm_budget():
    # recall_at_budget is already 0 for a configuration that exceeds the budget.
    assert promotion_allowed({'recall_at_budget': 1.0}, {'recall_at_budget': 0.0})
    assert promotion_allowed({'recall_at_budget': 0.75}, {'recall_at_budget': 0.5})


def test_equal_or_lower_recall_is_not_promoted():
    assert not promotion_allowed({'recall_at_budget': 0.5}, {'recall_at_budget': 0.5})
    assert not promotion_allowed({'recall_at_budget': 0.0}, {'recall_at_budget': 0.0})
    assert not promotion_allowed({'recall_at_budget': 0.25}, {'recall_at_budget': 0.5})


def test_different_false_alarm_rates_no_longer_block_a_better_candidate():
    # The earlier reading demanded identical rates, which two thresholds never have.
    candidate = {'false_alarm_rate': 0.1, 'recall_at_budget': 1.0}
    incumbent = {'false_alarm_rate': 0.4, 'recall_at_budget': 0.0}
    assert promotion_allowed(candidate, incumbent)
