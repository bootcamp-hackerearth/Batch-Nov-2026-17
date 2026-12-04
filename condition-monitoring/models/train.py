"""Create a version record for the transparent rule-based baseline.

This module does not train a machine-learning model. The name is retained to
match the supplied project structure; the Sprint 1 version records the current
rule threshold for evaluation and traceability.
"""

from datetime import datetime
from config import ANOMALY_SCORE
from storage import load_records, save_records


def register_baseline() -> dict:
    versions = load_records("model_versions")
    version_number = len(versions) + 1
    record = {
        "version": f"rules-v{version_number}",
        "trained_on_to": datetime.now().isoformat(),
        "threshold": ANOMALY_SCORE,
        "recall_at_budget": 0.0,
        "precision_test": 0.0,
        "median_lead_hours": 0.0,
        "promoted": not bool(versions),
        "method": "rule_based_baseline_not_machine_learning",
    }
    versions.append(record)
    save_records("model_versions", versions)
    return record


if __name__ == "__main__":
    print(register_baseline())
