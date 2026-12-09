from condition_monitoring.ingest.validity import validate_reading

def test_temperature_at_valid_lower_and_upper_limits():
    assert validate_reading({"indicator":"temperature","value":-40})["valid"]
    assert validate_reading({"indicator":"temperature","value":250})["valid"]

def test_unknown_indicator_is_rejected():
    result = validate_reading({"indicator":"pressure","value":10})
    assert not result["valid"]
    assert result["invalid_reason"] == "unsupported_indicator"

def test_non_numeric_value_is_rejected():
    assert validate_reading({"indicator":"current","value":"high"})["valid"] is False
