import pytest
from app import app, init_db, DB_PATH

@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    monkeypatch.setattr('app.DB_PATH', tmp_path / 'test.db')
    init_db()

@pytest.fixture
def client():
    app.config['TESTING'] = True
    return app.test_client()

def test_confirm_creates_work_order_and_updates_alert(client):
    r = client.post('/api/v1/alerts/ALT-0001/confirm', json={'technician_note':'Inspect vibration'})
    assert r.status_code == 201
    assert 'work_order_id' in r.json and 'due_by' in r.json
    again = client.post('/api/v1/alerts/ALT-0001/confirm', json={})
    assert again.status_code == 409

def test_false_alarm_updates_status(client):
    r = client.post('/api/v1/alerts/ALT-0002/false-alarm', json={'reason':'Sensor reading verified as normal'})
    assert r.status_code == 200
    assert r.json == {'status':'false_alarm'}
    again = client.post('/api/v1/alerts/ALT-0002/false-alarm', json={'reason':'duplicate'})
    assert again.status_code == 409

def test_confirm_non_new_alert_returns_409(client):
    r = client.post('/api/v1/alerts/ALT-0003/confirm', json={})
    assert r.status_code == 409

def test_unknown_alert_returns_404(client):
    r = client.post('/api/v1/alerts/ALT-9999/false-alarm', json={'reason':'test'})
    assert r.status_code == 404
