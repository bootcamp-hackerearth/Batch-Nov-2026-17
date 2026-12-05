def _validate_counts(count, total):
    if (
        type(count) is not int
        or type(total) is not int
    ):
        raise ValueError("Counts must be integers")

    if count < 0 or total < 0:
        raise ValueError("Counts cannot be negative")

    if count > total:
        raise ValueError("Count cannot exceed total")


def calculate_precision(true_alerts, total_alerts):
    _validate_counts(true_alerts, total_alerts)

    if total_alerts == 0:
        return 0.0

    return true_alerts / total_alerts


def calculate_recall(detected_failures, total_failures):
    _validate_counts(detected_failures, total_failures)

    if total_failures == 0:
        return 0.0

    return detected_failures / total_failures

def evaluate_model(
    true_alerts,
    total_alerts,
    detected_failures,
    total_failures
):
    return {
        "precision": calculate_precision(
            true_alerts, total_alerts
        ),
        "recall": calculate_recall(
            detected_failures, total_failures
        )
    }


def demonstrate_evaluation():
    print("MODEL EVALUATION - SAMPLE VALUES")

    results = evaluate_model(
        true_alerts=8,
        total_alerts=10,
        detected_failures=8,
        total_failures=12
    )

    for metric, value in results.items():
        print(f"{metric.title()}: {value:.2%}")


def generate_labelled_records(records):
    for asset_id, failed, alerted in records:
        yield {
            "asset_id": asset_id,
            "failed": failed,
            "alerted": alerted
        }


def evaluate_records(records):
    true_alerts = 0
    total_alerts = 0
    detected_failures = 0
    total_failures = 0

    for record in records:
        if record["alerted"]:
            total_alerts += 1

        if record["failed"]:
            total_failures += 1

        if record["failed"] and record["alerted"]:
            true_alerts += 1
            detected_failures += 1

    return evaluate_model(
        true_alerts,
        total_alerts,
        detected_failures,
        total_failures
    )


def demonstrate_generators():
    print("\nGENERATOR-BASED EVALUATION")

    sample_records = (
        [("A001", True, True)] * 8
        + [("A001", True, False)] * 2
        + [("A002", False, True)] * 2
        + [("A002", False, False)] * 3
    )

    records = generate_labelled_records(sample_records)

    results = evaluate_records(records)

    for metric, value in results.items():
        print(f"{metric.title()}: {value:.2%}")

def should_promote_model(
    current_recall: float,
    candidate_recall: float,
    current_false_alarm_rate: float,
    candidate_false_alarm_rate: float
) -> bool:

    metrics = [
        current_recall,
        candidate_recall,
        current_false_alarm_rate,
        candidate_false_alarm_rate
    ]

    if not all(0 <= value <= 1 for value in metrics):
        raise ValueError("Metrics must be between 0 and 1")

    return (
        candidate_recall > current_recall
        and candidate_false_alarm_rate == current_false_alarm_rate
    )


def demonstrate_promotion() -> None:
    print("\nMODEL PROMOTION - SAMPLE METRICS")

    promoted = should_promote_model(
        current_recall=0.80,
        candidate_recall=0.90,
        current_false_alarm_rate=0.10,
        candidate_false_alarm_rate=0.10
    )

    print("Current recall: 80%")
    print("Candidate recall: 90%")
    print("False alarm rate: 10%")
    print("Eligible for promotion:", promoted)

if __name__ == "__main__":
    demonstrate_evaluation()
    demonstrate_generators()
    demonstrate_promotion()
