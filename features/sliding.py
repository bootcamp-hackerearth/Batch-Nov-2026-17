"""F-02: every 10 minutes per asset, compute features from a 1-hour sliding window."""
from datetime import timedelta

from features.windows import compute_window_features
from timeutils import to_datetime

WINDOW_MINUTES = 60
STEP_MINUTES = 10


def _round_up(moment, step_minutes):
    base = moment.replace(second=0, microsecond=0)
    if base < moment:
        base += timedelta(minutes=1)
    extra = base.minute % step_minutes
    if extra:
        base += timedelta(minutes=step_minutes - extra)
    return base


def window_ends(first_ts, last_ts, window_minutes=WINDOW_MINUTES,
                step_minutes=STEP_MINUTES):
    """Window end times every 10 minutes, once a full hour of data exists."""
    first = to_datetime(first_ts) + timedelta(minutes=window_minutes)
    last = to_datetime(last_ts)

    ends = []
    current = _round_up(first, step_minutes)
    while current <= last:
        ends.append(current)
        current += timedelta(minutes=step_minutes)
    return ends


def build_windows(asset_id, sensors, store):
    """Slide a 1-hour window over the stored readings, step = 10 minutes."""
    by_indicator = {sensor.indicator: sensor.sensor_id for sensor in sensors}
    vibration_id = by_indicator.get("vibration_rms")
    if vibration_id is None or store.count(vibration_id) == 0:
        return []

    features = []
    ends = window_ends(store.first_timestamp(vibration_id),
                       store.last_timestamp(vibration_id))

    for end in ends:
        start = end - timedelta(minutes=WINDOW_MINUTES)

        def window_of(indicator):
            sensor_id = by_indicator.get(indicator)
            return store.get(sensor_id, start, end) if sensor_id else []

        feature = compute_window_features(
            asset_id, end,
            window_of("vibration_rms"),
            window_of("temperature"),
            window_of("current"),
        )
        if feature is not None:
            features.append(feature)

    return features
