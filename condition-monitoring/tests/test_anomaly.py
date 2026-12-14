from models.entities import WindowFeature
from detection.anomaly import calculate_anomaly_score, is_anomalous


def test_anomaly_score_and_threshold():
    feature = WindowFeature("A1", "2026-01-01T10:00:00", 8.0, 8.0, 0, 50, 0, 5)
    score = calculate_anomaly_score(feature, "II")
    assert score >= 0.70
    assert score < 1.0
    assert is_anomalous(score) is True


def test_normal_machine_values_do_not_raise_rule_based_anomaly():
    feature = WindowFeature("A2", "2026-01-01T10:00:00", 2.5, 2.5, 0, 60, 0, 8)
    score = calculate_anomaly_score(feature, "I")
    assert score == 0.0
    assert is_anomalous(score) is False