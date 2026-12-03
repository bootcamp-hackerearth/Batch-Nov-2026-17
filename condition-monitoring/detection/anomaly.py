
def is_anomaly_alert_triggered(
    anomaly_scores: list[float],
    threshold: float = 0.70,
    consecutive_windows: int = 3
) -> bool:
    """
    Check whether the latest consecutive windows exceed
    the anomaly score threshold.

    F-04: Alert when 3 consecutive windows have scores >= 0.70.
    """

    if threshold < 0 or threshold > 1:
        raise ValueError("Threshold must be between 0 and 1")

    if consecutive_windows < 1:
        raise ValueError("Consecutive windows must be at least 1")

    if len(anomaly_scores) < consecutive_windows:
        return False

    latest_scores = anomaly_scores[-consecutive_windows:]

    return all(
        score >= threshold
        for score in latest_scores
    )
