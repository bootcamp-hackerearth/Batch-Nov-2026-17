from datetime import datetime

from config import ANOMALY_SCORE
from budget.false_alarms import check_false_alarm_budget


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

class AnomalyDetector:
    def __init__(self, asset_id, threshold=ANOMALY_SCORE):
        self.asset_id = asset_id
        self.threshold = threshold

    def assess(self, anomaly_scores, open_alert=False):
        return should_raise_anomaly(
            anomaly_scores, open_alert, self.threshold
        )


class BudgetAwareAnomalyDetector(AnomalyDetector):
    def __init__(self, asset_id, threshold=ANOMALY_SCORE):
        super().__init__(asset_id, threshold)
        self.adjustment = None

    def review_budget(self, false_alarm_count, reviewed_at):
        self.adjustment = check_false_alarm_budget(
            self.asset_id, false_alarm_count, reviewed_at
        )

        return self.adjustment

    def effective_threshold(self, checked_at):
        if self.adjustment is not None:
            expires_at = self.adjustment["expires_at"]

            if expires_at is not None and checked_at < expires_at:
                return round(
                    self.threshold +
                    self.adjustment["threshold_increase"], 2
                )

        return self.threshold

    def assess(self, anomaly_scores, open_alert=False, checked_at=None):
        if checked_at is None:
            checked_at = datetime.now().astimezone()

        return should_raise_anomaly(
            anomaly_scores,
            open_alert,
            self.effective_threshold(checked_at)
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


def demonstrate_budget():
    print("\nBUDGET-AWARE ANOMALY DETECTION")
    reviewed_at = datetime.fromisoformat(
        "2026-11-30T10:00:00+05:30"
    )

    scores = [0.71, 0.72, 0.74]

    detector = AnomalyDetector("A001")
    adjusted = BudgetAwareAnomalyDetector("A001")

    result = adjusted.review_budget(3, reviewed_at)

    print("Asset:", adjusted.asset_id)
    print("Original threshold:", detector.threshold)
    print("False alarms this week:", 3)
    print("Adjusted threshold:",
          adjusted.effective_threshold(reviewed_at))
    print("Adjustment expires:", result["expires_at"])
    print("Review task:", result["review_task"])

    print("Anomaly scores:", scores)
    print("Original alert:", detector.assess(scores))
    print("Adjusted alert:",
          adjusted.assess(scores, checked_at=reviewed_at))

    print("Threshold after expiry:",
          adjusted.effective_threshold(result["expires_at"]))

if __name__ == "__main__":
    demonstrate_anomaly()
    demonstrate_budget()