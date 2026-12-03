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


if __name__ == "__main__":
    demonstrate_evaluation()
