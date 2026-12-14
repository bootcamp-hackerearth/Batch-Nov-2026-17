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


def record_evaluated_version(candidate, test_from, test_to):
    """Persist evaluated rule versions; compare only identical test periods."""
    from evaluation.metrics import promotion_allowed
    versions = load_records('model_versions')
    incumbent = next((v for v in reversed(versions) if v.get('promoted')), None)
    period = {'test_from':test_from.isoformat(),'test_to':test_to.isoformat()}
    comparable = incumbent and all(incumbent.get(k)==v for k,v in period.items()) and 'recall_at_budget' in incumbent
    comparison = next((v for v in reversed(versions) if v.get('threshold') == (incumbent['threshold'] if incumbent else ANOMALY_SCORE) and all(v.get(k)==val for k,val in period.items()) and 'recall_at_budget' in v), None)
    promoted = (incumbent is None and candidate['threshold'] == ANOMALY_SCORE) or bool((comparison or (incumbent if comparable else None)) and promotion_allowed(candidate, comparison or incumbent))
    record = dict(candidate, **period, activated_at=datetime.now().isoformat(), version=f'rules-v{len(versions)+1}', promoted=promoted, precision_test=candidate['precision'], trained_on_to=None)
    if promoted:
        for v in versions:
            if v.get('promoted'): v['was_promoted']=True
            v['promoted']=False
    versions.append(record)
    save_records('model_versions',versions)
    return record


def baseline_at(stamp):
    """Use the threshold effective at the window timestamp, not a future promotion."""
    versions = load_records("model_versions")
    eligible = [v for v in versions if (v.get("promoted") or v.get("was_promoted"))
                and v.get("activated_at") and datetime.fromisoformat(v["activated_at"]) <= stamp]
    return max(eligible, key=lambda v: v["activated_at"])["threshold"] if eligible else ANOMALY_SCORE
