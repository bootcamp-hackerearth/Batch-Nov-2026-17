from detection.thresholds import detect_vibration_alert
from detection.health import sensor_health
from models.entities import Reading
from datetime import datetime, timedelta

def test_three_high_readings_create_alert(sample_asset, high_vibration_readings):
    alert = detect_vibration_alert(sample_asset, "S-TEST", high_vibration_readings, "ALT-1")
    assert alert is not None
    assert alert.asset_id == "M-TEST"

def test_low_readings_do_not_create_alert(sample_asset):
    now = datetime.now()
    readings = [Reading("S-TEST", 2.0, now - timedelta(minutes=i)) for i in range(3)]
    assert detect_vibration_alert(sample_asset, "S-TEST", readings, "ALT-2") is None

def test_sensor_health_is_healthy():
    now = datetime.now()
    assert sensor_health([Reading("S1", 1.0, now)], now) == "HEALTHY"
