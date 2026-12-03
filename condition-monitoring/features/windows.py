
from datetime import datetime, timedelta
from math import fsum

from models.entities import Reading, Sensor, WindowFeature


def _mean(values: list[float]) -> float:
    return fsum(values) / len(values)


def _calculate_kurtosis(values: list[float]) -> float:
    """Calculate population standardized fourth moment."""

    mean_value = _mean(values)
    variance = _mean([(value - mean_value) ** 2 for value in values])

    if variance == 0:
        return 0.0

    fourth_moment = _mean([(value - mean_value) ** 4 for value in values])

    return fourth_moment / (variance ** 2)


def _calculate_temperature_slope(
    readings: list[Reading],
    window_start: datetime
) -> float:
    """Calculate temperature slope in degrees Celsius per hour."""

    if len(readings) < 2:
        raise ValueError("At least two temperature readings are required")

    # Convert timestamps into hours from the window start.
    x_values = [
        (reading.ts - window_start).total_seconds() / 3600
        for reading in readings
    ]
    y_values = [reading.value for reading in readings]

    x_mean = _mean(x_values)
    y_mean = _mean(y_values)

    denominator = fsum((x - x_mean) ** 2 for x in x_values)

    if denominator == 0:
        return 0.0

    numerator = fsum(
        (x - x_mean) * (y - y_mean)
        for x, y in zip(x_values, y_values)
    )

    return numerator / denominator


def calculate_window_features(
    asset_id: str,
    readings: list[Reading],
    sensors: list[Sensor],
    window_end: datetime
) -> WindowFeature:
    """
    Calculate F-02 features for one asset over the preceding hour.

    Window interval: (window_end - 1 hour, window_end]
    Invalid readings are excluded.
    """

    window_start = window_end - timedelta(hours=1)

    # Find sensors belonging to this asset.
    asset_sensors = {
        sensor.sensor_id: sensor
        for sensor in sensors
        if sensor.asset_id == asset_id
    }

    # Keep valid readings from the one-hour window.
    grouped = {
        "vibration_rms": [],
        "temperature": [],
        "current": [],
    }

    for reading in readings:
        sensor = asset_sensors.get(reading.sensor_id)

        if sensor is None or not reading.valid:
            continue

        if not (window_start < reading.ts <= window_end):
            continue

        if sensor.indicator in grouped:
            grouped[sensor.indicator].append(reading)

    vibration = grouped["vibration_rms"]
    temperature = grouped["temperature"]
    current = grouped["current"]

    if not vibration:
        raise ValueError("No valid vibration readings in the window")

    if not temperature:
        raise ValueError("No valid temperature readings in the window")

    if not current:
        raise ValueError("No valid current readings in the window")

    vibration_values = [reading.value for reading in vibration]
    temperature_values = [reading.value for reading in temperature]
    current_values = [reading.value for reading in current]

    return WindowFeature(
        asset_id=asset_id,
        window_end=window_end,
        vibration_rms=_mean(vibration_values),
        vibration_peak=max(vibration_values),
        vibration_kurtosis=_calculate_kurtosis(vibration_values),
        temperature_mean=_mean(temperature_values),
        temperature_slope=_calculate_temperature_slope(
            temperature,
            window_start
        ),
        current_mean=_mean(current_values),
    )

def calculate_feature_windows(
    asset_id: str,
    readings: list[Reading],
    sensors: list[Sensor],
    first_window_end: datetime,
    number_of_windows: int,
    interval_minutes: int = 10
) -> list[WindowFeature]:
    """
    Calculate features at successive window-end times.

    Each calculation uses the preceding one-hour sliding window.
    By default, calculations are spaced 10 minutes apart.
    """

    if number_of_windows < 1:
        raise ValueError("Number of windows must be at least 1")

    if interval_minutes < 1:
        raise ValueError("Window interval must be at least 1 minute")

    results = []

    for index in range(number_of_windows):
        window_end = first_window_end + timedelta(
            minutes=index * interval_minutes
        )

        feature = calculate_window_features(
            asset_id=asset_id,
            readings=readings,
            sensors=sensors,
            window_end=window_end
        )

        results.append(feature)

    return results
