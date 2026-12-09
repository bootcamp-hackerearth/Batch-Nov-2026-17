from condition_monitoring.detection.thresholds import detect_threshold_alerts

def make_windows(vib, temp):
    return [{"window_end":f"2026-12-08T10:{m:02d}:00+00:00",
             "vibration_rms":vib,"temperature_mean":temp} for m in (0,10,20)]

def test_class_one_limit_is_four_point_five():
    alerts = detect_threshold_alerts({"asset_id":"A1","asset_class":"I"}, make_windows(4.6,30))
    assert any(a["indicator"] == "vibration_rms" for a in alerts)

def test_temperature_alert_after_three_windows():
    alerts = detect_threshold_alerts({"asset_id":"A1","asset_class":"II"}, make_windows(2,86))
    assert any(a["indicator"] == "temperature" for a in alerts)

def test_budget_adjustment_is_added_to_vibration_limit():
    alerts = detect_threshold_alerts({"asset_id":"A1","asset_class":"II"}, make_windows(7.12,30), 0.05)
    assert alerts == []
