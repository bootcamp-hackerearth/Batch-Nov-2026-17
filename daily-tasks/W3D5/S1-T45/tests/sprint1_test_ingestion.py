from condition_monitoring.ingest.validity import validate_reading
from condition_monitoring.ingest.readings import ingest_readings
from condition_monitoring.storage import load_records

def test_valid_reading_is_accepted():
    result = validate_reading({"indicator":"vibration_rms","value":5.2})
    assert result["valid"] is True

def test_negative_vibration_is_invalid():
    result = validate_reading({"indicator":"vibration_rms","value":-1})
    assert result["valid"] is False

def test_ingestion_persists_valid_and_invalid_rows():
    accepted, invalid = ingest_readings([
        {"sensor_id":"S1","asset_id":"A1","indicator":"vibration_rms","ts":"2026-12-08T10:00:00+00:00","value":5},
        {"sensor_id":"S1","asset_id":"A1","indicator":"vibration_rms","ts":"2026-12-08T10:00:01+00:00","value":-1},
    ])
    assert (accepted, invalid) == (1,1)
    assert len(load_records("readings")) == 2
