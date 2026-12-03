from config import ANOMALY_SCORE


def should_raise_anomaly(
    anomaly_scores,
    open_alert=False,
    threshold=ANOMALY_SCORE
):
    if len(anomaly_scores) < 3:
        return False

    if open_alert:
        return False

    recent_scores = anomaly_scores[-3:]

    return all(
        score >= threshold
        for score in recent_scores
    )


def demonstrate_anomaly():
    print("ANOMALY ALERT CHECK")

    asset_id = "A001"
    anomaly_scores = [0.55, 0.72, 0.81, 0.85]

    result = should_raise_anomaly(anomaly_scores)

    print("Asset:", asset_id)
    print("Anomaly scores:", anomaly_scores)
    print("Threshold:", ANOMALY_SCORE)
    print("Raise anomaly alert:", result)

    print(
        "With existing open alert:",
        should_raise_anomaly(anomaly_scores, open_alert=True)
    )


if __name__ == "__main__":
    demonstrate_anomaly()
