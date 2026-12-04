import pytest
from datetime import datetime
from ingest.readings import create_reading, reading_batches
from ingest.validity import validate_reading
from exceptions.custom_exceptions import ValidationError
from models.entities import Reading

def test_valid_reading_is_created():
    reading = create_reading("S1", "vibration_rms", 5.2, datetime.now())
    assert reading.value == 5.2
    assert reading.valid is True

@pytest.mark.parametrize("value", [-1, 101])
def test_invalid_vibration_is_rejected(value):
    with pytest.raises(ValidationError):
        validate_reading("vibration_rms", value)

def test_batches_are_lazy_and_grouped():
    readings = [Reading("S1", float(i), datetime.now()) for i in range(5)]
    batches = list(reading_batches(readings, 2))
    assert [len(batch) for batch in batches] == [2, 2, 1]
