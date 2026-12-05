"""F-03 Threshold alerts, R-01 vibration limit, R-02 temperature limit."""
import config
from detection.alerts import new_alert
from detection.runs import WINDOWS_NEEDED, find_runs


def vibration_limit(machine_class):
    """R-01: 7.1 mm/s for Class II machines, 4.5 mm/s for Class I."""
    machine_class = machine_class.strip().upper()
    if machine_class == "II":
        return config.VIB_LIMIT_CLASS_II
    if machine_class == "I":
        return config.VIB_LIMIT_CLASS_I
    raise ValueError(f"Unknown machine class: {machine_class!r}")


def _alerts_above(asset, features, indicator, attribute, limit, needed):
    flags = []
    for feature in features:
        value = getattr(feature, attribute)
        flags.append(value is not None and value > limit)   # "exceeds" = strictly above

    ends = [feature.window_end for feature in features]
    return [
        new_alert(asset.asset_id, "threshold", indicator, features[i].window_end)
        for i in find_runs(flags, needed, ends)
    ]


def vibration_alerts(asset, features, needed=WINDOWS_NEEDED):
    limit = vibration_limit(asset.machine_class)
    return _alerts_above(asset, features, "vibration_rms",
                         "vibration_rms", limit, needed)


def temperature_alerts(asset, features, needed=WINDOWS_NEEDED):
    return _alerts_above(asset, features, "temperature",
                         "temperature_mean", config.TEMP_LIMIT_C, needed)
