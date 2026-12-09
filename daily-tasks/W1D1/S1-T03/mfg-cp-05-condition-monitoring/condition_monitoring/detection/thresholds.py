"""F-03/R-01/R-02: persistent engineering-limit threshold alerts."""
from ..config import VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II, TEMP_LIMIT_C


def vibration_limit(asset: dict) -> float:
    return VIB_LIMIT_CLASS_I if asset["asset_class"] == "I" else VIB_LIMIT_CLASS_II


def detect_threshold_alerts(asset: dict, windows: list[dict]) -> list[dict]:
    """Create one alert per continuous run after three consecutive breaches."""
    ordered = sorted(windows, key=lambda window: window["window_end"])
    alerts = []
    vibration_limit_value = vibration_limit(asset)

    for index in range(2, len(ordered)):
        previous = ordered[index - 3] if index >= 3 else None
        last_three = ordered[index - 2:index + 1]

        vibration_breach = all(
            float(window.get("vibration_rms", 0.0)) > vibration_limit_value
            for window in last_three
        )
        vibration_was_already_alerting = (
            previous is not None
            and float(previous.get("vibration_rms", 0.0)) > vibration_limit_value
        )
        if vibration_breach and not vibration_was_already_alerting:
            alerts.append({
                "type": "threshold", "indicator": "vibration_rms",
                "raised_at": last_three[-1]["window_end"],
                "reason": f"vibration exceeded {vibration_limit_value} mm/s for 3 windows",
            })

        temperature_breach = all(
            float(window.get("temperature_mean", 0.0)) > TEMP_LIMIT_C
            for window in last_three
        )
        temperature_was_already_alerting = (
            previous is not None
            and float(previous.get("temperature_mean", 0.0)) > TEMP_LIMIT_C
        )
        if temperature_breach and not temperature_was_already_alerting:
            alerts.append({
                "type": "threshold", "indicator": "temperature",
                "raised_at": last_three[-1]["window_end"],
                "reason": f"temperature mean exceeded {TEMP_LIMIT_C} C for 3 windows",
            })

    return alerts
