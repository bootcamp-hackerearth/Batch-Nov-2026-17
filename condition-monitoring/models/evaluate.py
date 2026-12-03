def calculate_precision(true_alerts, total_alerts):
    if total_alerts == 0:
        return 0.0

    return true_alerts / total_alerts


def calculate_recall(detected_failures, total_failures):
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

if __name__ == "__main__":
    demonstrate_evaluation()
    demonstrate_generators()
