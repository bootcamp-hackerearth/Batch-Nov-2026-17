import pytest

from ingest.validity import is_valid_reading


@pytest.mark.parametrize("indicator, value, expected", [
    ("vibration_rms", 0, True),          # boundary is valid
    ("vibration_rms", 100, True),
    ("vibration_rms", -0.1, False),
    ("vibration_rms", 100.1, False),
    ("temperature", -20, True),
    ("temperature", 150, True),
    ("temperature", -20.5, False),
    ("temperature", 150.5, False),
    ("current", 12.0, True),
    ("vibration_rms", float("nan"), False),
    ("vibration_rms", "abc", False),
    ("vibration_rms", None, False),
])
def test_is_valid_reading(indicator, value, expected):
    assert is_valid_reading(indicator, value) is expected
