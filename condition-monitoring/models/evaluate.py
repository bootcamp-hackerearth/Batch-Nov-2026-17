"""Project-facing evaluation functions."""

from evaluation.metrics import evaluate_alerts
from storage import load_records


def run_evaluation() -> dict:
    return evaluate_alerts(load_records("alerts"), load_records("failures"))


if __name__ == "__main__":
    print(run_evaluation())
