import pytest

from models.entities import WindowFeature
from detection.thresholds import threshold_conditions, has_three_consecutive


@pytest.mark.parametrize("machine_class,limit", [("I", 4.5), ("II", 7.1)])
def test_class_vibration_limits(machine_class, limit):
    feature = WindowFeature("A1", "2026-01-01T10:00:00", limit + 1, limit + 1, 0, 40, 0, 2)
    assert "vibration_rms" in threshold_conditions(feature, machine_class)


def test_three_consecutive_persistence():
    assert has_three_consecutive([False, True, True, True]) is True
    assert has_three_consecutive([True, True, False]) is False