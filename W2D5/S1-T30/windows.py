"""F-02: calculate rolling one-hour features for each 10-minute endpoint."""
from datetime import datetime, timedelta, timezone
from math import sqrt
from statistics import mean, pstdev
from ..models import WindowFeature

def _parse_time(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

def _slope_per_hour(points: list[tuple[datetime, float]]) -> float:
    if len(points) < 2:
        return 0.0
    origin = min(t for t, _ in points)
    xs = [(t-origin).total_seconds()/3600 for t, _ in points]
    ys = [v for _, v in points]
    xbar, ybar = mean(xs), mean(ys)
    denom = sum((x-xbar)**2 for x in xs)
    return 0.0 if denom == 0 else sum((x-xbar)*(y-ybar) for x,y in zip(xs,ys))/denom

def calculate_window_features(asset_id: str, readings: list[dict],
                              window_end: datetime | None = None) -> WindowFeature:
    end = window_end or datetime.now(timezone.utc)
    start = end - timedelta(hours=1)
    valid = [r for r in readings if r.get("asset_id") == asset_id and r.get("valid", True)
             and start <= _parse_time(r["ts"]) <= end]
    def vals(indicator):
        return [float(r["value"]) for r in valid if r["indicator"] == indicator]
    vib = vals("vibration_rms")
    temp_rows = [( _parse_time(r["ts"]), float(r["value"]) )
                 for r in valid if r["indicator"] == "temperature"]
    temps = [v for _,v in temp_rows]
    currents = vals("current")
    if not vib and not temps and not currents:
        raise ValueError(f"No valid readings for {asset_id} in the one-hour window")
    if len(vib) >= 2:
        mu = mean(vib)
        sd = pstdev(vib)
        kurtosis = 0.0 if sd == 0 else mean(((v-mu)/sd)**4 for v in vib)
    else:
        kurtosis = 0.0
    return WindowFeature(
        asset_id=asset_id, window_end=end.isoformat(),
        vibration_rms=mean(vib) if vib else 0.0,
        vibration_peak=max(vib) if vib else 0.0,
        vibration_kurtosis=kurtosis,
        temperature_mean=mean(temps) if temps else 0.0,
        temperature_slope=_slope_per_hour(temp_rows),
        current_mean=mean(currents) if currents else 0.0,
    )
