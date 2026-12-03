
from statistics import median

from models.entities import Alert, Asset, FailureEvent


def evaluate_model(
    alerts: list[Alert],
    failures: list[FailureEvent],
    assets: list[Asset]
) -> dict:
    """
    Calculate precision, recall and median lead time.

    A confirmed alert is matched to the earliest unmatched
    subsequent failure for the same asset.

    Lead time = failure time - first matched alert time.
    """

    confirmed_alerts = sorted(
        [
            alert for alert in alerts
            if alert.status == "confirmed"
        ],
        key=lambda alert: alert.raised_at
    )

    sorted_failures = sorted(
        failures,
        key=lambda failure: failure.failed_at
    )

    asset_classes = {
        asset.asset_id: asset.asset_class
        for asset in assets
    }

    matched_alert_ids = set()
    matched_failure_ids = set()
    lead_times_by_class = {}

    for failure in sorted_failures:
        # Find the first unmatched confirmed alert
        # for this asset, raised before the failure.
        matching_alert = next(
            (
                alert for alert in confirmed_alerts
                if alert.asset_id == failure.asset_id
                and alert.alert_id not in matched_alert_ids
                and alert.raised_at <= failure.failed_at
            ),
            None
        )

        if matching_alert is None:
            continue

        matched_alert_ids.add(matching_alert.alert_id)
        matched_failure_ids.add(failure.failure_id)

        lead_hours = (
            failure.failed_at - matching_alert.raised_at
        ).total_seconds() / 3600

        asset_class = asset_classes.get(failure.asset_id)

        if asset_class is not None:
            lead_times_by_class.setdefault(
                asset_class, []
            ).append(lead_hours)

    true_positives = len(matched_alert_ids)

    false_positives = (
        len(confirmed_alerts) - true_positives
    )

    false_negatives = (
        len(sorted_failures) - len(matched_failure_ids)
    )

    precision = (
        true_positives / len(confirmed_alerts)
        if confirmed_alerts else 0.0
    )

    recall = (
        true_positives / len(sorted_failures)
        if sorted_failures else 0.0
    )

    median_lead_hours = {
        asset_class: median(hours)
        for asset_class, hours in lead_times_by_class.items()
    }

    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "precision": precision,
        "recall": recall,
        "median_lead_hours_by_asset_class": median_lead_hours,
    }
