from condition_monitoring.detection.thresholds import detect_threshold_alerts


def make_windows(vib, temp):
    return [
        {"window_end": f"2026-12-08T10:{minute:02d}:00+00:00",
         "vibration_rms": vib, "temperature_mean": temp}
        for minute in (0, 10, 20)
    ]


def test_class_one_limit_is_four_point_five():
    alerts = detect_threshold_alerts(
        {"asset_id": "A1", "asset_class": "I"}, make_windows(4.6, 30)
    )
    assert any(alert["indicator"] == "vibration_rms" for alert in alerts)


def test_temperature_alert_after_three_windows():
    alerts = detect_threshold_alerts(
        {"asset_id": "A1", "asset_class": "II"}, make_windows(2, 86)
    )
    assert any(alert["indicator"] == "temperature" for alert in alerts)


def test_physical_vibration_limit_is_not_changed_by_anomaly_score_budget():
    # R-05 raises the anomaly-score threshold; ISO vibration limits stay fixed.
    alerts = detect_threshold_alerts(
        {"asset_id": "A1", "asset_class": "II"}, make_windows(7.12, 30)
    )
    assert any(alert["indicator"] == "vibration_rms" for alert in alerts)


def test_continuous_vibration_breach_creates_one_alert():
    windows = make_windows(8.0, 30) + [
        {"window_end": "2026-12-08T10:30:00+00:00",
         "vibration_rms": 8.0, "temperature_mean": 30}
    ]
    alerts = detect_threshold_alerts({"asset_class": "II"}, windows)
    assert len([alert for alert in alerts if alert["indicator"] == "vibration_rms"]) == 1
