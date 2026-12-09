from condition_monitoring.detection.thresholds import detect_threshold_alerts

def test_class_two_vibration_requires_three_consecutive_windows():
    asset = {"asset_id":"A1","asset_class":"II"}
    windows = [{"window_end":f"2026-12-08T10:{m:02d}:00+00:00",
                "vibration_rms":7.2,"temperature_mean":25} for m in (0,10,20)]
    alerts = detect_threshold_alerts(asset, windows)
    assert len(alerts) == 1
    assert alerts[0]["indicator"] == "vibration_rms"

def test_two_windows_do_not_raise_alert():
    asset = {"asset_id":"A1","asset_class":"II"}
    windows = [{"window_end":f"2026-12-08T10:{m:02d}:00+00:00",
                "vibration_rms":7.2,"temperature_mean":25} for m in (0,10)]
    assert detect_threshold_alerts(asset, windows) == []
