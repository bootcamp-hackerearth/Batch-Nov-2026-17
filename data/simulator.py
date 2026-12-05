"""Tiny sensor simulator for demos and tests (1 reading per second).

The asset runs healthy, then vibration and temperature drift upwards after
`degrade_after_minutes`. Same seed -> same data. A few readings are made
invalid on purpose to show rule R-08.
"""
import random
from datetime import timedelta

from ingest.readings import build_reading


def simulate_readings(sensors, start, minutes, degrade_after_minutes=None,
                      seed=1, interval_seconds=1, bad_every=997):
    """Yield Reading objects for every sensor of one asset."""
    rng = random.Random(seed)
    total = int(minutes * 60 / interval_seconds)

    for step in range(total):
        moment = start + timedelta(seconds=step * interval_seconds)
        minutes_in = step * interval_seconds / 60

        drift = 0.0
        if degrade_after_minutes is not None and minutes_in > degrade_after_minutes:
            drift = (minutes_in - degrade_after_minutes) / 20     # +3 per hour

        for sensor in sensors:
            if sensor.indicator == "vibration_rms":
                value = 3.0 + drift * 1.5 + rng.gauss(0, 0.2)
            elif sensor.indicator == "temperature":
                value = 60.0 + drift * 4 + rng.gauss(0, 0.3)
            else:
                value = 12.0 + rng.gauss(0, 0.1)

            if bad_every and step and step % bad_every == 0 and sensor.indicator == "vibration_rms":
                value = -5.0                                      # sensor glitch -> invalid

            yield build_reading(sensor, moment, round(value, 3))
