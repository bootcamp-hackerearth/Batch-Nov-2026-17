from condition_monitoring.detection.thresholds import detect_threshold_alerts

def test_class_ii_alert_after_three_consecutive_windows():
    asset = {"asset_id":"M-101", "asset_class":"II"}
    windows = [{"window_end":f"2026-12-08T10:{m:02d}:00+00:00",
                "vibration_rms":7.2, "temperature_mean":40} for m in (0,10,20)]
    assert detect_threshold_alerts(asset, windows)[0]["indicator"] == "vibration_rms"
