from detection.rules import detect_alerts
from tests.helpers import features_every_10_min, make_asset


def test_detect_alerts_combines_r01_r02_r03():
    features = features_every_10_min(
        vibrations=[8, 8, 8], temperatures=[90, 90, 90], scores=[0.9, 0.9, 0.9])
    alerts = detect_alerts(make_asset("II"), features)
    assert sorted((a.type, a.indicator) for a in alerts) == [
        ("anomaly", "anomaly_score"),
        ("threshold", "temperature"),
        ("threshold", "vibration_rms"),
    ]


def test_detect_alerts_is_quiet_for_a_healthy_asset():
    features = features_every_10_min(
        vibrations=[3, 3, 3], temperatures=[60, 60, 60], scores=[0.1, 0.1, 0.1])
    assert detect_alerts(make_asset("II"), features) == []


def test_a_raised_anomaly_threshold_is_respected():
    features = features_every_10_min(scores=[0.72, 0.72, 0.72])
    assert len(detect_alerts(make_asset(), features, 0.70)) == 1
    assert detect_alerts(make_asset(), features, 0.75) == []
