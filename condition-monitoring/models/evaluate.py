"""F-08 Evaluation (TDD section 15) and R-07 promotion rule. Pure functions."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from statistics import median
from typing import Iterable, Mapping, Optional

HORIZON = timedelta(days=14)   # alert/failure matching window
BUDGET_PER_WEEK = 2            # R-05: false alarms per asset per week

# An alert is (asset_id, raised_at). A failure is (asset_id, failed_at).


def _utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def evaluate(alerts, failures) -> dict:
    """
    precision = true alerts / all alerts
    recall    = failures with an alert in the 14 days before failure / all failures
    median_lead_hours = median over failures of (failure time - first alert time)
    A false alarm is an alert with no failure on that asset within 14 days after it.
    """
    false_alarms = []
    true_count = 0
    for asset, raised in alerts:
        if any(a == asset and raised <= failed <= raised + HORIZON for a, failed in failures):
            true_count += 1
        else:
            false_alarms.append((asset, raised))

    leads = []
    for asset, failed in failures:
        first = min(
            (raised for a, raised in alerts
             if a == asset and failed - HORIZON <= raised <= failed),
            default=None,
        )
        if first is not None:
            leads.append((failed - first).total_seconds() / 3600)

    return {
        "precision": true_count / len(alerts) if alerts else None,
        "recall": len(leads) / len(failures) if failures else None,
        "median_lead_hours": median(leads) if leads else None,  # caught failures only
        "false_alarms": false_alarms,
    }


def evaluate_in_period(
    alerts: Iterable[tuple[str, datetime]],
    failures: Iterable[tuple[str, datetime]],
    test_from: datetime,
    test_to: datetime,
) -> dict:
    """Filter alerts and failures to [test_from, test_to] and compute evaluation metrics."""
    start = _utc(test_from)
    end = _utc(test_to)
    period_alerts = [
        (asset, _utc(raised))
        for asset, raised in alerts
        if start <= _utc(raised) <= end
    ]
    period_failures = [
        (asset, _utc(failed))
        for asset, failed in failures
        if start <= _utc(failed) <= end
    ]
    return evaluate(period_alerts, period_failures)


def within_budget(false_alarms, test_from: datetime, budget: int = BUDGET_PER_WEEK) -> bool:
    """True if no asset has more than `budget` false alarms in any 7-day week."""
    per_asset_week = Counter(
        (asset, (raised - test_from).days // 7) for asset, raised in false_alarms
    )
    return all(n <= budget for n in per_asset_week.values())


def recall_at_budget(alerts_by_threshold: dict, failures, test_from: datetime,
                     budget: int = BUDGET_PER_WEEK) -> dict:
    """
    FOR each threshold value: evaluate alerts on the test period.
    recall_at_budget = max recall where false alarms per asset per week <= budget.
    alerts_by_threshold: {threshold: [(asset_id, raised_at), ...]}
    """
    best = {"recall_at_budget": None, "threshold": None, "metrics": None}
    for threshold in sorted(alerts_by_threshold, reverse=True):  # ties keep higher threshold
        m = evaluate(alerts_by_threshold[threshold], failures)
        if m["recall"] is None or not within_budget(m["false_alarms"], test_from, budget):
            continue
        if best["recall_at_budget"] is None or m["recall"] > best["recall_at_budget"]:
            best = {"recall_at_budget": m["recall"], "threshold": threshold, "metrics": m}
    return best


def should_promote(new_recall_at_budget: Optional[float],
                   current_recall_at_budget: Optional[float]) -> bool:
    """R-07: promote only if recall at budget is higher than the current model's."""
    if new_recall_at_budget is None:
        return False
    if current_recall_at_budget is None:   # no current model to beat
        return True
    return new_recall_at_budget > current_recall_at_budget


def can_promote_at_same_rate(
    candidate: Mapping[str, Optional[float]],
    current: Mapping[str, Optional[float]],
    rate_tolerance: float = 0.0,
) -> bool:
    """Promote only if candidate and current share the same false_alarm_rate and candidate recall is higher."""
    cand_rate = candidate.get("false_alarm_rate")
    curr_rate = current.get("false_alarm_rate")
    if cand_rate is None or curr_rate is None:
        return False
    if abs(cand_rate - curr_rate) > rate_tolerance:
        return False
    return should_promote(
        candidate.get("recall_at_budget"),
        current.get("recall_at_budget"),
    )