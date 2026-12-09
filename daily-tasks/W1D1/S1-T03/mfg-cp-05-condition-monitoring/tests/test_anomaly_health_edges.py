from datetime import datetime, timezone, timedelta
from condition_monitoring.detection.anomaly import anomaly_alerts
from condition_monitoring.detection.health import check_sensor_health

def test_anomaly_alert_requires_three_consecutive_windows():
    windows = [{"asset_id":"A1","window_end":f"2026-12-08T10:{m:02d}:00+00:00","anomaly_score":0.8}
               for m in (0,10,20)]
    assert len(anomaly_alerts("A1", windows)) == 1

def test_stuck_sensor_after_sixty_minutes_of_identical_values():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    rows = [{"sensor_id":"S1","ts":(now-timedelta(minutes=m)).isoformat(),"value":5}
            for m in (60,30,0)]
    alerts = check_sensor_health(rows, now)
    assert any(a["type"] == "sensor_stuck" for a in alerts)

def test_other_sensor_readings_do_not_affect_requested_sensor():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    rows = [{"sensor_id":"S1","ts":now.isoformat(),"value":1},
            {"sensor_id":"S2","ts":(now-timedelta(minutes=40)).isoformat(),"value":2}]
    alerts = check_sensor_health(rows, now)
    assert [a["sensor_id"] for a in alerts] == ["S2"]
