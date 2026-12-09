"""F-03 and R-01/R-02: persistent vibration and temperature thresholds."""
from ..config import VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II, TEMP_LIMIT_C

def vibration_limit(asset: dict) -> float:
    return VIB_LIMIT_CLASS_I if asset["asset_class"] == "I" else VIB_LIMIT_CLASS_II

def detect_threshold_alerts(asset: dict, windows: list[dict], threshold_increment: float = 0.0) -> list[dict]:
    ordered = sorted(windows, key=lambda w: w["window_end"])
    alerts = []
    vib_limit = vibration_limit(asset) + threshold_increment
    for i in range(2, len(ordered)):
        last3 = ordered[i-2:i+1]
        if all(float(w["vibration_rms"]) > vib_limit for w in last3):
            alerts.append({"type":"threshold", "indicator":"vibration_rms",
                           "raised_at":last3[-1]["window_end"],
                           "reason":f"vibration exceeded {vib_limit} mm/s for 3 windows"})
        if all(float(w["temperature_mean"]) > TEMP_LIMIT_C for w in last3):
            alerts.append({"type":"threshold", "indicator":"temperature",
                           "raised_at":last3[-1]["window_end"],
                           "reason":f"temperature mean exceeded {TEMP_LIMIT_C} C for 3 windows"})
    # Keep only the first occurrence for each indicator in a continuous exceedance run.
    unique, seen = [], set()
    for alert in alerts:
        key = (alert["indicator"], alert["raised_at"])
        if key not in seen:
            unique.append(alert); seen.add(key)
    return unique
