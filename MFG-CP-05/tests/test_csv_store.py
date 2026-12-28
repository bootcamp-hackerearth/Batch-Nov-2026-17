from datetime import datetime
from pathlib import Path

from app.extensions import db
from app.models import Asset, Sensor, SensorReading
from app.cli.csv_store import export_readings, import_readings


def test_csv_export_then_import_survives_restart(tmp_path, client):
    with client.application.app_context():
        db.session.add(Asset(
            asset_id="CSV-A", name="CSV Pump", asset_class="II",
            criticality="B", zone="Z1"
        ))
        db.session.add(Sensor(
            sensor_id="CSV-S", asset_id="CSV-A",
            indicator="vibration_rms", unit="mm/s"
        ))
        db.session.add(SensorReading(
            sensor_id="CSV-S", reading_time=datetime(2026, 6, 1, 10), value=3.5
        ))
        db.session.commit()
        target = tmp_path / "readings.csv"
        assert export_readings(target) == 1
        db.session.query(SensorReading).filter_by(sensor_id="CSV-S").delete()
        db.session.commit()
        result = import_readings(target)
        assert result["imported"] == 1
        assert SensorReading.query.filter_by(sensor_id="CSV-S").count() == 1


def test_csv_missing_file_is_handled(tmp_path, client):
    with client.application.app_context():
        result = import_readings(tmp_path / "not-there.csv")
        assert result["missing_file"] == 1
