"""Pure functions for summarising readings in a one-hour window."""
from datetime import datetime, timedelta
from statistics import mean
from typing import Iterable
from models.entities import Reading, WindowFeature
from utils.decorators import timed

@timed("Feature calculation")
def calculate_window_features(asset_id: str, indicator: str, readings: Iterable[Reading],
                              end_time: datetime | None = None, minutes: int = 60) -> WindowFeature:
    end = end_time or datetime.now()
    start = end - timedelta(minutes=minutes)
    selected = [r for r in readings if r.valid and start <= r.timestamp <= end]
    values = [r.value for r in selected]
    return WindowFeature(
        asset_id=asset_id, indicator=indicator,
        mean=round(mean(values), 2) if values else None,
        peak=max(values) if values else None,
        count=len(values), window_start=start, window_end=end
    )

def group_readings_by_sensor(readings: Iterable[Reading]) -> dict[str, list[Reading]]:
    grouped: dict[str, list[Reading]] = {}
    for reading in readings:
        grouped.setdefault(reading.sensor_id, []).append(reading)
    return grouped
