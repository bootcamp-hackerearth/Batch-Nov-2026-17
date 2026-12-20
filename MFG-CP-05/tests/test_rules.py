from datetime import datetime, timedelta
from app.extensions import db
from app.models import Asset, Sensor, SensorReading, Threshold, Alert, FailureRecord

def seed_sensor():
    db.session.add(Asset(asset_id="A1",name="Pump",asset_class="II",criticality="A",zone="Z1"))
    db.session.add(Sensor(sensor_id="S1",asset_id="A1",indicator="vibration_rms",unit="mm/s"))
    db.session.add(Threshold(indicator="vibration_rms",asset_class="II",limit_value=7.1))
    db.session.commit()

def test_trend_rule_triggers_at_ratio_above_1_3(client):
    with client.application.app_context():
        seed_sensor(); start=datetime(2026,6,1)
        for i in range(144):
            db.session.add(SensorReading(sensor_id="S1",reading_time=start+timedelta(minutes=10*i),value=3))
        for i in range(6):
            db.session.add(SensorReading(sensor_id="S1",reading_time=start+timedelta(minutes=10*(144+i)),value=4.2))
        db.session.commit()
    response=client.post('/api/rules/run')
    assert response.json['created_alerts']==1
    with client.application.app_context():
        assert Alert.query.first().alert_type == "trend"

def test_sensor_silent_after_thirty_minutes(client):
    with client.application.app_context():
        seed_sensor(); db.session.add(SensorReading(sensor_id="S1",reading_time=datetime(2026,6,1,9,25),value=3.0)); db.session.commit()
    response=client.get('/api/health/sensors?as_of=2026-06-01T10:00:00')
    assert response.json['sensors'][0]['status']=='silent'
    assert response.json['assets'][0]['health']=='silent'

def test_detection_summary_uses_fourteen_day_window(client):
    with client.application.app_context():
        seed_sensor(); failed=datetime(2026,6,20,10)
        db.session.add(FailureRecord(asset_id='A1',failed_at=failed,failure_mode='bearing'))
        db.session.add(Alert(asset_id='A1',indicator='vibration_rms',alert_type='threshold',first_reading_time=failed-timedelta(days=10),raised_at=failed-timedelta(days=10)))
        db.session.commit()
    result=client.get('/api/report/detection').json
    assert result['detected_failures']==1 and result['total_failures']==1


def test_trend_rule_finds_earlier_spike_even_when_latest_values_return_to_baseline(client):
    with client.application.app_context():
        seed_sensor()
        start = datetime(2026, 6, 1)
        values = [3.0] * 144 + [4.2] * 6 + [3.0] * 10
        for i, value in enumerate(values):
            db.session.add(SensorReading(
                sensor_id="S1", reading_time=start + timedelta(minutes=10 * i), value=value
            ))
        db.session.commit()
    response = client.post("/api/rules/run")
    assert response.status_code == 200
    with client.application.app_context():
        alert = Alert.query.first()
        assert alert is not None and alert.alert_type == "trend"
        assert alert.first_reading_time == start + timedelta(minutes=144 * 10)
