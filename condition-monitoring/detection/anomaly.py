"""F-04 / R-03 Anomaly alert (TDD section 15). Decision logic is pure: no DB, no clock."""
from __future__ import annotations

from typing import Optional, Sequence

ANOMALY_SCORE = 0.70       # R-03 default threshold (config: ANOMALY_SCORE)
CONSECUTIVE_WINDOWS = 3    # R-03: 3 consecutive anomalous windows


def score_window(model, features: Sequence[float]) -> float:
    """
    score = isolation_forest(model_for_asset).score(features)

    scikit-learn's IsolationForest.score_samples() returns NEGATIVE values
    (closer to -1 = more anomalous). Flip the sign so the score is higher
    = more anomalous, which is what "score >= 0.70" assumes.
    """
    return float(-model.score_samples([list(features)])[0])


def is_anomalous(score: Optional[float], threshold: float = ANOMALY_SCORE) -> bool:
    """anomalous = score >= threshold. A missing score is never anomalous."""
    return score is not None and score >= threshold


def should_raise_anomaly_alert(
    recent_scores: Sequence[Optional[float]],
    threshold: float = ANOMALY_SCORE,
    has_open_anomaly_alert: bool = False,
    windows: int = CONSECUTIVE_WINDOWS,
) -> bool:
    """
    IF last 3 windows all anomalous and no open anomaly alert for asset
    THEN create alert type 'anomaly'.

    recent_scores: this asset's window scores, oldest first, newest last.
    threshold:     0.70, or the raised threshold from F-05 (0.75 for 7 days).
    """
    if has_open_anomaly_alert:
        return False
    last = recent_scores[-windows:]
    if len(last) < windows:
        return False
    return all(is_anomalous(s, threshold) for s in last)