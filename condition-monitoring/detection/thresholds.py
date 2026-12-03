
from datetime import timedelta

from models.entities import Asset, WindowFeature


def check_threshold_alerts(
    features: list[WindowFeature],
    asset: Asset,
    consecutive_windows: int = 3,
    interval_minutes: int = 10
) -> list[str]:

    if consecutive_windows < 1:
        raise ValueError("Consecutive windows must be at least 1")

    if interval_minutes < 1:
        raise ValueError("Interval must be at least 1 minute")

    if asset.asset_class == "I":
        vibration_limit = 4.5
    elif asset.asset_class == "II":
        vibration_limit = 7.1
    else:
        raise ValueError("Asset class must be I or II")

    asset_features = sorted(
        [
            feature for feature in features
            if feature.asset_id == asset.asset_id
        ],
        key=lambda feature: feature.window_end
    )

    if len(asset_features) < consecutive_windows:
        return []

    latest_features = asset_features[-consecutive_windows:]

    for previous, current in zip(
        latest_features,
        latest_features[1:]
    ):
        expected_end = previous.window_end + timedelta(
            minutes=interval_minutes
        )

        if current.window_end != expected_end:
            return []

    triggered_indicators = []

    if all(
        feature.vibration_rms > vibration_limit
        for feature in latest_features
    ):
        triggered_indicators.append("vibration_rms")

    if all(
        feature.temperature_mean > 85.0
        for feature in latest_features
    ):
        triggered_indicators.append("temperature")

    return triggered_indicators
