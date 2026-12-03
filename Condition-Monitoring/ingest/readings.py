"""Reading ingestion and lazy batch processing."""
from datetime import datetime
from itertools import islice
from typing import Iterable, Iterator
from models.entities import Reading
from ingest.validity import validate_reading

def create_reading(sensor_id: str, indicator: str, value: float, timestamp: datetime | None = None) -> Reading:
    validate_reading(indicator, value)
    return Reading(sensor_id=sensor_id, value=float(value), timestamp=timestamp or datetime.now())

def reading_batches(readings: Iterable[Reading], batch_size: int = 100) -> Iterator[list[Reading]]:
    """Yield batches lazily; does not load the entire iterable into memory."""
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero")
    iterator = iter(readings)
    while batch := list(islice(iterator, batch_size)):
        yield batch

def reading_values(readings: Iterable[Reading]) -> Iterator[float]:
    """Generator expression-style pipeline for valid reading values."""
    return (reading.value for reading in readings if reading.valid)
