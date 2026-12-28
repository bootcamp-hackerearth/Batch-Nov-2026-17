from datetime import datetime, timedelta
from app.extensions import db
from app.models import Asset, Sensor, SensorReading, Threshold, Alert

def seed_sensor():
    db.session.add(Asset(asset_id="A1",name="Pump",asset_class="II",criticality="A",zone="Z1"))
    db.session.add(Sensor(sensor_id="S1",asset_id="A1",indicator="vibration_rms",unit="mm/s"))
    db.session.add(Threshold(indicator="vibration_rms",asset_class="II",limit_value=7.1))
    db.session.commit()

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
