from datetime import datetime, timezone, timedelta
import pytest
from condition_monitoring.features.windows import calculate_window_features

def test_one_hour_window_features():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    readings = [
      {"asset_id":"A1","indicator":"vibration_rms","value":4.0,"valid":True,"ts":(now-timedelta(minutes=20)).isoformat()},
      {"asset_id":"A1","indicator":"vibration_rms","value":6.0,"valid":True,"ts":(now-timedelta(minutes=10)).isoformat()},
      {"asset_id":"A1","indicator":"temperature","value":80.0,"valid":True,"ts":(now-timedelta(minutes=20)).isoformat()},
      {"asset_id":"A1","indicator":"temperature","value":82.0,"valid":True,"ts":(now-timedelta(minutes=10)).isoformat()},
      {"asset_id":"A1","indicator":"current","value":10.0,"valid":True,"ts":(now-timedelta(minutes=10)).isoformat()},
    ]
    result = calculate_window_features("A1", readings, now)
    assert result.vibration_rms == 5.0
    assert result.vibration_peak == 6.0
    assert result.temperature_mean == 81.0
    assert result.current_mean == 10.0

def test_empty_window_raises():
    with pytest.raises(ValueError):
        calculate_window_features("A1", [], datetime.now(timezone.utc))
