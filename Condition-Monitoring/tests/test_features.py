from datetime import datetime, timedelta
from models.entities import Reading
from features.windows import calculate_window_features

def test_window_mean_peak_and_count():
    now = datetime.now()
    readings = [Reading("S1", value, now - timedelta(minutes=5)) for value in [2.0, 4.0, 6.0]]
    result = calculate_window_features("M1", "vibration_rms", readings, now)
    assert result.mean == 4.0
    assert result.peak == 6.0
    assert result.count == 3
