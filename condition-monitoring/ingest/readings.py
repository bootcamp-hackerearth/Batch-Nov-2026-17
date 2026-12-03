"""F-01 Sensor data ingestion: in-memory time series per sensor (no DB, no API)."""
from __future__ import annotations

import bisect
from datetime import datetime, timezone
from typing import Iterable, Optional

from entities import Asset, Reading, Sensor

MIN_RATE_HZ = 1.0  # BRD F-01: ingest at 1 Hz or better
INDICATORS = ("vibration_rms", "temperature", "current")  # mm/s, deg C, A


def _utc(ts: datetime) -> datetime:
    """Timezone-aware UTC; naive datetimes are assumed to be UTC."""
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


class ReadingStore:
    def __init__(self) -> None:
        self._assets: dict[str, Asset] = {}
        self._sensors: dict[str, Sensor] = {}
        self._by_asset: dict[tuple[str, str], str] = {}  # (asset_id, indicator) -> sensor_id
        self._ts: dict[str, list[datetime]] = {}         # sensor_id -> sorted timestamps
        self._readings: dict[str, list[Reading]] = {}    # sensor_id -> readings, same order

    def register_asset(self, asset: Asset) -> None:
        self._assets[asset.asset_id] = asset

    def register_sensor(self, sensor: Sensor) -> None:
        if sensor.asset_id not in self._assets:
            raise ValueError(f"unknown asset: {sensor.asset_id}")
        if sensor.indicator not in INDICATORS:
            raise ValueError(f"indicator must be one of {INDICATORS}, got {sensor.indicator!r}")
        self._sensors[sensor.sensor_id] = sensor
        self._by_asset[(sensor.asset_id, sensor.indicator)] = sensor.sensor_id
        self._ts.setdefault(sensor.sensor_id, [])
        self._readings.setdefault(sensor.sensor_id, [])

    def ingest(self, readings: Iterable[Reading]) -> int:
        """Store readings in time order per sensor. Returns the number stored.

        Unknown sensor_id raises ValueError before anything is stored.
        A duplicate (sensor_id, ts) is ignored; the first reading is kept.
        """
        batch = list(readings)
        for r in batch:
            if r.sensor_id not in self._sensors:
                raise ValueError(f"unknown sensor: {r.sensor_id}")

        stored = 0
        for r in batch:
            r.ts = _utc(r.ts)
            ts_list = self._ts[r.sensor_id]
            pos = bisect.bisect_left(ts_list, r.ts)
            if pos < len(ts_list) and ts_list[pos] == r.ts:
                continue
            ts_list.insert(pos, r.ts)
            self._readings[r.sensor_id].insert(pos, r)
            stored += 1
        return stored

    def get_readings(self, asset_id: str, indicator: str,
                     start: Optional[datetime] = None,
                     end: Optional[datetime] = None) -> list[Reading]:
        """One asset's readings for an indicator with start < ts <= end, oldest first."""
        sensor_id = self._by_asset.get((asset_id, indicator))
        if sensor_id is None:
            raise KeyError(f"no {indicator} sensor for asset {asset_id}")
        ts_list = self._ts[sensor_id]
        lo = bisect.bisect_right(ts_list, _utc(start)) if start is not None else 0
        hi = bisect.bisect_right(ts_list, _utc(end)) if end is not None else len(ts_list)
        return self._readings[sensor_id][lo:hi]

    def observed_rate_hz(self, asset_id: str, indicator: str,
                         start: datetime, end: datetime) -> float:
        """Readings per second over (start, end]; compare with MIN_RATE_HZ."""
        seconds = (_utc(end) - _utc(start)).total_seconds()
        if seconds <= 0:
            raise ValueError("end must be after start")
        return len(self.get_readings(asset_id, indicator, start, end)) / seconds