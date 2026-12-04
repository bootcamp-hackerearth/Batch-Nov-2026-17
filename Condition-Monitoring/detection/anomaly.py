"""Anomaly detection using consecutive anomaly scores."""

from typing import Iterable

from config import SETTINGS
from models.entities import Alert


def anomaly_alert(
    asset_id: str,
    scores: Iterable[float],
    alert_id: str
) -> Alert | None:
    recent_scores = list(scores)[-SETTINGS.consecutive_windows:]

    if (
        len(recent_scores) == SETTINGS.consecutive_windows
        and all(score >= SETTINGS.anomaly_score for score in recent_scores)
    ):
        return Alert(
            alert_id,
            asset_id,
            "anomaly_score",
            f"Anomaly score exceeded {SETTINGS.anomaly_score} "
            f"for {SETTINGS.consecutive_windows} consecutive windows"
        )

    return None