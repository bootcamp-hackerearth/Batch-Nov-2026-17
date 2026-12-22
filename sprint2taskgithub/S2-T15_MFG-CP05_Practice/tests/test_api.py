import sqlite3
from pathlib import Path
import pytest
from app import create_app, DB_PATH

@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr("app.DB_PATH", db_path)
    conn = sqlite3.connect(db_path)
    conn.executescript("""
    CREATE TABLE asset (asset_id TEXT PRIMARY KEY, name TEXT, class TEXT,
                        criticality TEXT, installed_on TEXT);
    CREATE TABLE window_feature (asset_id TEXT, window_end TEXT,
      vibration_rms REAL, vibration_peak REAL, vibration_kurtosis REAL,
      temperature_mean REAL, temperature_slope REAL, current_mean REAL,
      anomaly_score REAL);
    CREATE TABLE alert (alert_id TEXT PRIMARY KEY, asset_id TEXT, type TEXT,
      indicator TEXT, raised_at TEXT, status TEXT, work_order_id TEXT,
      reviewed_by TEXT);
    INSERT INTO asset VALUES ('M-101','Motor','II','A','2025-01-01');
    INSERT INTO alert VALUES ('ALT-1','M-101','threshold','vibration_rms',
      '2026-12-13T09:00:00Z','new',NULL,NULL);
    """)
    conn.commit()
    conn.close()
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()

def test_health_existing_asset_returns_summary(client):
    response = client.get("/api/v1/assets/M-101/health")
    assert response.status_code == 200
    assert set(response.json) == {"status", "indicators", "open_alerts"}
    assert response.json["open_alerts"] == 1

def test_health_unknown_asset_returns_404(client):
    assert client.get("/api/v1/assets/UNKNOWN/health").status_code == 404

def test_alerts_filter_by_status_and_asset(client):
    response = client.get("/api/v1/alerts?status=new&asset_id=M-101")
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["asset_id"] == "M-101"

def test_alerts_no_match_returns_empty_list(client):
    response = client.get("/api/v1/alerts?status=confirmed&asset_id=M-101")
    assert response.status_code == 200
    assert response.json == []
