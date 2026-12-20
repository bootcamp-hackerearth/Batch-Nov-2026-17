from datetime import datetime
from app.extensions import db
from app.models import Asset, Sensor, Threshold, Alert

def setup_data():
    db.session.add(Asset(asset_id='A-101',name='Main pump',asset_class='II',criticality='A',zone='Z1'))
    db.session.add(Sensor(sensor_id='S-1',asset_id='A-101',indicator='vibration_rms',unit='mm/s'))
    db.session.add(Threshold(indicator='vibration_rms',asset_class='II',limit_value=7.1))
    db.session.commit()

def test_api_rules_requires_dates(client, app):
    response=client.post('/api/rules/run',json={'from':'2026-06-01'})
    assert response.status_code==422

def test_api_unknown_alert_status_is_400(client):
    assert client.get('/api/alerts?status=new').status_code==400

def test_api_assets_list(client, app):
    with app.app_context(): setup_data()
    response=client.get('/api/assets')
    assert response.status_code==200 and response.json[0]['asset_id']=='A-101'

def test_api_crud_asset(client):
    response=client.post('/api/v1/assets',json={'asset_id':'A-500','name':'Test','asset_class':'I','criticality':'B'})
    assert response.status_code==201
    assert client.get('/api/v1/assets/A-500').status_code==200
    assert client.put('/api/v1/assets/A-500',json={'criticality':'C'}).status_code==200
    assert client.delete('/api/v1/assets/A-500').status_code==200

def test_cors_header(client):
    response=client.get('/api/assets',headers={'Origin':'http://localhost:3000'})
    assert response.headers.get('Access-Control-Allow-Origin')=='*'
