from datetime import datetime, timedelta
from app.extensions import db
from app.models import Asset, Sensor, SensorReading, Threshold, Alert, FailureRecord

def seed():
    db.session.add(Asset(asset_id="A1",name="Pump",asset_class="II",criticality="A",zone="Z1"))
    db.session.add(Sensor(sensor_id="S1",asset_id="A1",indicator="vibration_rms",unit="mm/s"))
    db.session.add(Threshold(indicator="vibration_rms",asset_class="II",limit_value=7.1))
    db.session.commit()

def test_health_endpoint(client):
    assert client.get('/health').status_code==200

def test_assets_and_bad_asset_readings(client):
    with client.application.app_context(): seed()
    assert client.get('/api/assets').json[0]['asset_id']=='A1'
    assert client.get('/api/assets/missing/readings').status_code==404

def test_three_consecutive_threshold_values_create_one_alert(client):
    with client.application.app_context():
        seed(); start=datetime(2026,6,1,10)
        for i,v in enumerate([7.2,7.3,7.4]): db.session.add(SensorReading(sensor_id='S1',reading_time=start+timedelta(minutes=10*i),value=v))
        db.session.commit()
    result=client.post('/api/rules/run')
    assert result.status_code==200 and result.json['created_alerts']==1
    assert client.post('/api/rules/run').json['created_alerts']==0

def test_invalid_reading_counted(client):
    with client.application.app_context():
        seed(); db.session.add(SensorReading(sensor_id='S1',reading_time=datetime(2026,6,1),value=-1)); db.session.commit()
    assert client.post('/api/rules/run').json['invalid_readings']==1

def test_confirm_and_prevent_second_work_order(client):
    with client.application.app_context():
        seed(); now=datetime(2026,6,1,10)
        a=Alert(asset_id='A1',indicator='vibration_rms',alert_type='threshold',first_reading_time=now,raised_at=now)
        db.session.add(a); db.session.commit(); aid=a.alert_id
    first=client.post(f'/api/alerts/{aid}/confirm')
    assert first.status_code==201
    assert client.post(f'/api/alerts/{aid}/confirm').status_code==409

def test_false_alarm_requires_reason(client):
    with client.application.app_context():
        seed(); now=datetime(2026,6,1)
        a=Alert(asset_id='A1',indicator='vibration_rms',alert_type='threshold',first_reading_time=now,raised_at=now); db.session.add(a); db.session.commit(); aid=a.alert_id
    assert client.post(f'/api/alerts/{aid}/false-alarm',json={}).status_code==422
    assert client.post(f'/api/alerts/{aid}/false-alarm',json={'reason':'sensor inspection'}).status_code==200

def test_all_api_resources_respond(client):
    assert client.get('/api/alerts').status_code==200
    assert client.get('/api/health/sensors').status_code==200
    assert client.get('/api/report/detection').status_code==200


def test_versioned_api_prefix_is_supported(client):
    assert client.get('/api/v1/').status_code == 200
    assert client.get('/api/v1/assets').status_code == 200

def test_unversioned_api_prefix_is_supported(client):
    assert client.get('/api/').status_code == 200
    assert client.get('/api/assets').status_code == 200


def test_asset_readings_excludes_invalid_and_reports_count_header(client):
    with client.application.app_context():
        seed()
        db.session.add_all([
            SensorReading(sensor_id="S1", reading_time=datetime(2026, 6, 1, 10), value=3.2),
            SensorReading(sensor_id="S1", reading_time=datetime(2026, 6, 1, 10, 10), value=-1),
            SensorReading(sensor_id="S1", reading_time=datetime(2026, 6, 1, 10, 20), value=None),
        ])
        db.session.commit()
    response = client.get("/api/assets/A1/readings?indicator=vibration_rms&from=2026-06-01T00:00:00&to=2026-06-02T00:00:00")
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.headers["X-Invalid-Readings"] == "2"


def test_asset_crud_updates_and_deletes_database_row(client):
    created = client.post('/api/assets', json={
        'asset_id': 'A1000', 'name': 'Original', 'asset_class': 'II',
        'criticality': 'B', 'zone': 'ZONE-1'
    })
    assert created.status_code == 201
    assert created.json['asset_id'] == 'A1000'

    updated = client.put('/api/assets/A1000', json={
        'name': 'Updated Asset', 'zone': 'ZONE-2', 'criticality': 'A'
    })
    assert updated.status_code == 200
    assert updated.json['name'] == 'Updated Asset'
    assert updated.json['zone'] == 'ZONE-2'
    assert updated.json['criticality'] == 'A'

    fetched = client.get('/api/assets/A1000')
    assert fetched.status_code == 200
    assert fetched.json['name'] == 'Updated Asset'

    deleted = client.delete('/api/assets/A1000')
    assert deleted.status_code == 200
    assert deleted.json['deleted'] is True
    assert client.get('/api/assets/A1000').status_code == 404


def test_asset_delete_reports_dependencies_without_deleting_history(client):
    with client.application.app_context():
        seed()
    response = client.delete('/api/assets/A1')
    assert response.status_code == 409
    assert response.json['dependencies']['sensors'] == 1
    assert client.get('/api/assets/A1').status_code == 200


def test_sensor_update_changes_type_and_unit_when_no_readings_exist(client):
    with client.application.app_context():
        seed()
    response = client.put('/api/sensors/S1', json={
        'sensor_type': 'Temperature', 'unit': '°C'
    })
    assert response.status_code == 200
    assert response.json['indicator'] == 'temperature'
    assert response.json['unit'] == '°C'


def test_sensor_type_change_is_blocked_after_readings_exist(client):
    with client.application.app_context():
        seed()
        db.session.add(SensorReading(sensor_id='S1', reading_time=datetime(2026, 6, 1, 10), value=3.2))
        db.session.commit()
    response = client.put('/api/sensors/S1', json={
        'sensor_type': 'Temperature', 'unit': '°C'
    })
    assert response.status_code == 409
    assert client.get('/api/sensors/S1').json['indicator'] == 'vibration_rms'


def test_sensor_delete_returns_success_or_preserves_readings(client):
    with client.application.app_context():
        seed()
    deleted = client.delete('/api/sensors/S1')
    assert deleted.status_code == 200
    assert deleted.json['deleted'] is True
    assert client.get('/api/sensors/S1').status_code == 404

    with client.application.app_context():
        seed()
        db.session.add(SensorReading(sensor_id='S1', reading_time=datetime(2026, 6, 1, 10), value=3.2))
        db.session.commit()
    blocked = client.delete('/api/sensors/S1')
    assert blocked.status_code == 409
    assert blocked.json['reading_count'] == 1


def test_get_readings_supports_sensor_and_date_filters(client):
    with client.application.app_context():
        seed()
        db.session.add(SensorReading(sensor_id='S1', reading_time=datetime(2026, 6, 1, 10), value=3.2))
        db.session.commit()
    response = client.get('/api/readings?sensor_id=S1&from=2026-06-01T00:00:00&to=2026-06-02T00:00:00&limit=10')
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]['sensor_id'] == 'S1'
    assert client.get('/api/readings?from=bad&to=2026-06-02T00:00:00').status_code == 400
    assert client.get('/api/readings?from=2026-06-02T00:00:00&to=2026-06-01T00:00:00').status_code == 422
