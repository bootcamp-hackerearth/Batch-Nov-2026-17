"""Threshold alert rules with a three-window persistence check."""

from datetime import datetime
from config import TEMP_LIMIT_C, VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II
from models.entities import WindowFeature


def threshold_conditions(feature: WindowFeature, machine_class: str) -> list[str]:
    vibration_limit = VIB_LIMIT_CLASS_I if machine_class == "I" else VIB_LIMIT_CLASS_II
    conditions = []
    if feature.vibration_rms > vibration_limit:
        conditions.append("vibration_rms")
    if feature.temperature_mean > TEMP_LIMIT_C:
        conditions.append("temperature")
    return conditions


def has_three_consecutive(values: list[bool]) -> bool:
    return len(values) >= 3 and all(values[-3:])


def build_threshold_alert(asset_id: str, indicator: str, raised_at: str, alert_id: str):
    from models.entities import Alert
    return Alert(alert_id, asset_id, "threshold", indicator, raised_at)
