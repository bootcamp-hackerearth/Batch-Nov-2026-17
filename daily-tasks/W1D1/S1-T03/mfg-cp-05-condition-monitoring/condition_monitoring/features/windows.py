"""F-02: calculate one-hour rolling features at a ten-minute endpoint."""
from datetime import datetime, timedelta, timezone
from statistics import mean, pstdev
from ..models import WindowFeature


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _slope_per_hour(points: list[tuple[datetime, float]]) -> float:
    """Return least-squares temperature slope in degrees Celsius per hour."""
    if len(points) < 2:
        return 0.0
    origin = min(timestamp for timestamp, _ in points)
    x_values = [(timestamp - origin).total_seconds() / 3600 for timestamp, _ in points]
    y_values = [value for _, value in points]
    x_mean, y_mean = mean(x_values), mean(y_values)
    denominator = sum((x - x_mean) ** 2 for x in x_values)
    if denominator == 0:
        return 0.0
    return sum((x - x_mean) * (y - y_mean)
               for x, y in zip(x_values, y_values)) / denominator


def calculate_window_features(asset_id: str, readings: list[dict],
                              window_end: datetime | None = None) -> WindowFeature:
    end = window_end or datetime.now(timezone.utc)
    if end.tzinfo is None:
        end = end.replace(tzinfo=timezone.utc)
    start = end - timedelta(hours=1)

    valid = []
    for reading in readings:
        if reading.get("asset_id") != asset_id or not reading.get("valid", True):
            continue
        try:
            timestamp = _parse_time(reading["ts"])
            value = float(reading["value"])
        except (KeyError, TypeError, ValueError):
            continue
        if start <= timestamp <= end:
            valid.append((reading, timestamp, value))

    def values(indicator: str) -> list[float]:
        return [value for reading, _, value in valid
                if reading.get("indicator") == indicator]

    vibration = values("vibration_rms")
    temperature_points = [(timestamp, value) for reading, timestamp, value in valid
                          if reading.get("indicator") == "temperature"]
    temperatures = [value for _, value in temperature_points]
    currents = values("current")

    if not vibration and not temperatures and not currents:
        raise ValueError(f"No valid readings for {asset_id} in the one-hour window")

    if len(vibration) >= 2:
        average = mean(vibration)
        deviation = pstdev(vibration)
        kurtosis = (0.0 if deviation == 0 else
                    mean(((value - average) / deviation) ** 4 for value in vibration))
    else:
        kurtosis = 0.0

    return WindowFeature(
        asset_id=asset_id,
        window_end=end.isoformat(),
        vibration_rms=mean(vibration) if vibration else 0.0,
        vibration_peak=max(vibration) if vibration else 0.0,
        vibration_kurtosis=kurtosis,
        temperature_mean=mean(temperatures) if temperatures else 0.0,
        temperature_slope=_slope_per_hour(temperature_points),
        current_mean=mean(currents) if currents else 0.0,
    )
