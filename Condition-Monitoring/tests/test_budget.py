from budget.false_alarms import adjusted_threshold

def test_threshold_increases_when_budget_exceeded():
    assert adjusted_threshold(7.1, 3) == 7.15

def test_threshold_stays_same_within_budget():
    assert adjusted_threshold(7.1, 2) == 7.1
