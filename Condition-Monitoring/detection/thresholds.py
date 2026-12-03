"""Explainable threshold-based alert rules for the Sprint 1 baseline."""
from collections import defaultdict
from typing import Iterable
from config import SETTINGS
from models.entities import Asset, Reading, Alert
from exceptions.custom_exceptions import BusinessRuleError

def vibration_limit(machine_class: str) -> float:
    machine_class = machine_class.upper()
    if machine_class == "II":
        return SETTINGS.vib_limit_class_ii
    if machine_class == "I":
        return SETTINGS.vib_limit_class_i
    raise BusinessRuleError(f"Unsupported machine class: {machine_class}")

def detect_vibration_alert(asset: Asset, sensor_id: str, readings: Iterable[Reading],
                           alert_id: str) -> Alert | None:
    ordered = sorted((r for r in readings if r.sensor_id == sensor_id and r.valid),
                     key=lambda r: r.timestamp)
    limit = vibration_limit(asset.machine_class)
    recent = ordered[-SETTINGS.consecutive_windows:]
    if len(recent) == SETTINGS.consecutive_windows and all(r.value > limit for r in recent):
        return Alert(alert_id, asset.asset_id, "vibration_rms",
                     f"Vibration exceeded {limit} mm/s for {len(recent)} consecutive readings")
    return None

def detect_temperature_alert(asset: Asset, sensor_id: str, readings: Iterable[Reading],
                             alert_id: str) -> Alert | None:
    ordered = sorted((r for r in readings if r.sensor_id == sensor_id and r.valid),
                     key=lambda r: r.timestamp)
    recent = ordered[-SETTINGS.consecutive_windows:]
    if len(recent) == SETTINGS.consecutive_windows and all(r.value > SETTINGS.temp_limit_c for r in recent):
        return Alert(alert_id, asset.asset_id, "bearing_temperature",
                     f"Temperature exceeded {SETTINGS.temp_limit_c} C for {len(recent)} consecutive readings")
    return None
