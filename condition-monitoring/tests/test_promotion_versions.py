"""R-07 through the version records: same test period, same false alarm budget."""

from datetime import datetime

import storage
from models.train import record_evaluated_version

FROM, TO = datetime(2026, 1, 1), datetime(2026, 2, 1)


def candidate(threshold, recall_at_budget, precision=1.0):
    return {"threshold": threshold, "recall_at_budget": recall_at_budget, "precision": precision,
            "recall": recall_at_budget, "median_lead_hours": 24.0,
            "false_alarm_rate": 0.0, "false_alarms_per_asset_week": 0}


def test_default_threshold_is_registered_as_the_first_promoted_version():
    record = record_evaluated_version(candidate(0.70, 0.0), FROM, TO)
    assert record["promoted"] is True and record["version"] == "rules-v1"


def test_better_candidate_within_budget_replaces_an_incumbent_over_budget():
    record_evaluated_version(candidate(0.70, 0.0), FROM, TO)       # 0.70 exceeded the budget
    better = record_evaluated_version(candidate(0.75, 1.0), FROM, TO)
    assert better["promoted"] is True
    versions = storage.load_records("model_versions")
    assert [v["promoted"] for v in versions] == [False, True]


def test_equal_recall_does_not_replace_the_incumbent():
    record_evaluated_version(candidate(0.70, 0.0), FROM, TO)
    record_evaluated_version(candidate(0.75, 1.0), FROM, TO)
    same = record_evaluated_version(candidate(0.80, 1.0), FROM, TO)
    assert same["promoted"] is False
    assert [v["promoted"] for v in storage.load_records("model_versions")] == [False, True, False]


def test_a_different_test_period_is_never_compared():
    record_evaluated_version(candidate(0.70, 0.0), FROM, TO)
    other = record_evaluated_version(candidate(0.75, 1.0), datetime(2026, 3, 1), datetime(2026, 4, 1))
    assert other["promoted"] is False
