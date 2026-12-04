from datetime import timedelta
import pytest

from detection.thresholds import (
    ThresholdRule,
    ClassIVibrationRule,
    ClassIIVibrationRule,
    TemperatureRule,
    demonstrate_thresholds,
    demonstrate_oop
)

from detection.anomaly import (
    should_raise_anomaly,
    AnomalyDetector,
    BudgetAwareAnomalyDetector,
    demonstrate_anomaly,
    demonstrate_budget
)

from budget.false_alarms import check_false_alarm_budget


@pytest.mark.parametrize(
    "rule_class,limit,indicator",
    [
        (ClassIVibrationRule, 4.5, "Class I vibration"),
        (ClassIIVibrationRule, 7.1, "Class II vibration"),
        (TemperatureRule, 85, "Temperature")
    ]
)
def test_threshold_rules(rule_class, limit, indicator):
    rule = rule_class()

    assert rule.limit == limit
    assert rule.indicator() == indicator

    assert rule.should_raise_alert(
        [limit + 1] * 3
    )

    assert not rule.should_raise_alert(
        [limit] * 3
    )

    assert not rule.should_raise_alert(
        [limit + 1] * 2
    )

    assert not rule.should_raise_alert(
        [limit + 1, None, limit + 1]
    )


def test_abstract_class():
    with pytest.raises(TypeError):
        ThresholdRule(7.1)


def test_read_only_property():
    rule = ClassIIVibrationRule()

    with pytest.raises(AttributeError):
        rule.limit = 10


@pytest.mark.parametrize(
    "scores,open_alert,expected",
    [
        ([0.70, 0.71, 0.72], False, True),
        ([0.70, 0.69, 0.72], False, False),
        ([0.80, 0.90], False, False),
        ([0.80, 0.90, 0.95], True, False),
        ([], False, False)
    ]
)
def test_anomaly(scores, open_alert, expected):
    assert should_raise_anomaly(
        scores, open_alert
    ) is expected


def test_anomaly_detector():
    detector = AnomalyDetector("A001")

    assert detector.assess(
        [0.71, 0.72, 0.74]
    )


def test_false_alarm_budget(now):
    normal = check_false_alarm_budget(
        "A001", 2, now
    )

    assert normal["threshold_increase"] == 0
    assert normal["expires_at"] is None

    exceeded = check_false_alarm_budget(
        "A001", 3, now
    )

    assert exceeded["threshold_increase"] == 0.05

    assert exceeded["expires_at"] == (
        now + timedelta(days=7)
    )

    assert exceeded["review_task"]["asset_id"] == "A001"


def test_negative_false_alarm_count(now):
    with pytest.raises(ValueError):
        check_false_alarm_budget("A001", -1, now)


def test_budget_aware_detector(now):
    detector = BudgetAwareAnomalyDetector("A001")

    assert isinstance(detector, AnomalyDetector)

    assert detector.effective_threshold(
        now
    ) == pytest.approx(0.70)

    detector.review_budget(3, now)

    assert detector.effective_threshold(
        now
    ) == pytest.approx(0.75)

    assert not detector.assess(
        [0.71, 0.72, 0.74],
        checked_at=now
    )

    later = now + timedelta(days=8)

    assert detector.effective_threshold(
        later
    ) == pytest.approx(0.70)


@pytest.mark.parametrize(
    "demo,expected",
    [
        (demonstrate_thresholds, "THRESHOLD RULES"),
        (demonstrate_oop, "WINDOW FEATURE CALCULATIONS"),
        (demonstrate_anomaly, "ANOMALY ALERT CHECK"),
        (demonstrate_budget, "BUDGET-AWARE")
    ]
)
def test_detection_demos(demo, expected, capsys):
    demo()

    assert expected in capsys.readouterr().out
