from datetime import datetime

from detection.health import check_sensor_health


def test_silent_sensor_detection():
    now = datetime(2026, 1, 1, 12, 0)
    readings = [{"ts": "2026-01-01T11:00:00", "value": 4}]
    assert "sensor_silent" in check_sensor_health(readings, now)


def test_stuck_sensor_detection():
    now = datetime(2026, 1, 1, 12, 0)
    readings = [
        {"ts": "2026-01-01T10:00:00", "value": 4},
        {"ts": "2026-01-01T11:05:00", "value": 4},
    ]
    assert "sensor_stuck" not in check_sensor_health(readings, now)
    from datetime import timedelta
    readings = [{"ts": (now-timedelta(seconds=i)).isoformat(), "value": 4} for i in range(3601)]
    assert "sensor_stuck" in check_sensor_health(readings, now)