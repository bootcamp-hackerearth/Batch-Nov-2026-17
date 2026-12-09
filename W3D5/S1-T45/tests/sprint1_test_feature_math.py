from datetime import datetime, timezone, timedelta
import math
from condition_monitoring.features.windows import calculate_window_features

def test_kurtosis_of_sine_like_values_is_about_one_point_five():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    values = [math.sin(2*math.pi*i/32) for i in range(32)]
    rows = [{"asset_id":"A1","indicator":"vibration_rms","value":v,
             "valid":True,"ts":(now-timedelta(seconds=i)).isoformat()}
            for i,v in enumerate(values)]
    result = calculate_window_features("A1", rows, now)
    assert abs(result.vibration_kurtosis - 1.5) < 0.01

def test_invalid_readings_are_excluded():
    now = datetime(2026,12,8,10,0,tzinfo=timezone.utc)
    rows = [
      {"asset_id":"A1","indicator":"vibration_rms","value":4,"valid":True,"ts":now.isoformat()},
      {"asset_id":"A1","indicator":"vibration_rms","value":100,"valid":False,"ts":now.isoformat()},
    ]
    result = calculate_window_features("A1", rows, now)
    assert result.vibration_rms == 4
