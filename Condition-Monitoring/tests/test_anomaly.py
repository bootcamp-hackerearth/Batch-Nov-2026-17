from detection.anomaly import anomaly_alert


def test_three_consecutive_high_scores_create_alert():
    alert = anomaly_alert("M-101", [0.75, 0.80, 0.90], 0.70, "ALT-1")
    assert alert is not None


def test_low_score_does_not_create_alert():
    alert = anomaly_alert("M-101", [0.75, 0.60, 0.90], 0.70, "ALT-2")
    assert alert is None


def test_two_high_scores_do_not_create_alert():
    alert = anomaly_alert("M-101", [0.80, 0.90], 0.70, "ALT-3")
    assert alert is None