import pytest

from detection.anomaly import (anomaly_alerts, attach_scores, is_anomalous,
                               placeholder_scorer)
from tests.helpers import features_every_10_min, make_asset, make_feature


@pytest.mark.parametrize("score, expected", [
    (0.70, True),      # R-03: at or above
    (0.69, False),
    (0.95, True),
    (None, False),
])
def test_is_anomalous(score, expected):
    assert is_anomalous(score) is expected


def test_anomaly_alert_three_consecutive_scores():
    asset = make_asset()
    features = features_every_10_min(scores=[0.7, 0.8, 0.9])
    alerts = anomaly_alerts(asset, features)
    assert [a.type for a in alerts] == ["anomaly"]


def test_anomaly_alert_not_raised_when_run_is_broken_or_unscored():
    asset = make_asset()
    assert anomaly_alerts(asset, features_every_10_min(scores=[0.9, 0.9, 0.5, 0.9])) == []
    assert anomaly_alerts(asset, features_every_10_min(scores=[0.9, None, 0.9, 0.9])) == []


def test_raised_threshold_changes_the_result():
    asset = make_asset()
    features = features_every_10_min(scores=[0.72, 0.72, 0.72])
    assert len(anomaly_alerts(asset, features, threshold=0.70)) == 1
    assert anomaly_alerts(asset, features, threshold=0.75) == []


def test_placeholder_scorer_is_clamped_between_0_and_1():
    low = make_feature(0, vibration=1.0)
    high = make_feature(0, vibration=50.0)
    assert placeholder_scorer(low) == 0.0
    assert placeholder_scorer(high) == 1.0
    attach_scores([low, high])
    assert (low.anomaly_score, high.anomaly_score) == (0.0, 1.0)
