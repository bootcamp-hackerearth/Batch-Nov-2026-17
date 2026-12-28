import pytest
from datetime import datetime
from app.cli.exceptions import InputValidationError
from app.cli.validators import validate_indicator, parse_cli_datetime, validate_time_range


@pytest.mark.parametrize("indicator", ["vibration_rms", "temperature", "current"])
def test_valid_indicators_are_accepted(indicator):
    assert validate_indicator(indicator) == indicator


@pytest.mark.parametrize("indicator", ["", "vibration", "pressure", "VIBRATION_RMS"])
def test_invalid_indicators_raise_custom_exception(indicator):
    with pytest.raises(InputValidationError):
        validate_indicator(indicator)


def test_invalid_datetime_raises_custom_exception():
    with pytest.raises(InputValidationError):
        parse_cli_datetime("not-a-date")


def test_reversed_datetime_range_raises_custom_exception():
    with pytest.raises(InputValidationError):
        validate_time_range(datetime(2026, 6, 2), datetime(2026, 6, 1))
