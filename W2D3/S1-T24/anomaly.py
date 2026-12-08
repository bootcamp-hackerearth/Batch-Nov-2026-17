"""Explainable rule-based anomaly scoring; no machine-learning model is used."""

from config import ANOMALY_SCORE, TEMP_LIMIT_C, VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II
from models.entities import WindowFeature


def calculate_anomaly_score(feature: WindowFeature, machine_class: str) -> float:
    """Return a 0..1 severity score; normal values score 0 and limit breaches start at 0.70."""
    vibration_limit = VIB_LIMIT_CLASS_I if machine_class == "I" else VIB_LIMIT_CLASS_II
    ratios = []
    if vibration_limit and feature.vibration_rms > vibration_limit:
        ratios.append(feature.vibration_rms / vibration_limit)
    if TEMP_LIMIT_C and feature.temperature_mean > TEMP_LIMIT_C:
        ratios.append(feature.temperature_mean / TEMP_LIMIT_C)
    if not ratios:
        return 0.0
    highest_ratio = max(ratios)
    return min(1.0, ANOMALY_SCORE + (highest_ratio - 1.0) * (1.0 - ANOMALY_SCORE))


def is_anomalous(score: float, threshold: float = ANOMALY_SCORE) -> bool:
    return score >= threshold
