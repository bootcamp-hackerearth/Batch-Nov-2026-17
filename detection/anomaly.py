"""F-04 anomaly ALERT rule and R-03 (3 consecutive windows with score >= 0.70).

Training the isolation forest per asset is OUT OF SCOPE for now (excluded in the
Week 3 Day 1 plan). The anomaly_score is therefore expected to arrive on each
WindowFeature from outside. placeholder_scorer() is only a stand-in so the
pipeline and the demo can run until the real model is built.
"""
import config
from detection.alerts import new_alert
from detection.runs import WINDOWS_NEEDED, find_runs


def is_anomalous(score, threshold=None):
    """R-03: a score AT OR ABOVE the threshold is anomalous."""
    if threshold is None:
        threshold = config.ANOMALY_SCORE
    return score is not None and score >= threshold


def anomaly_alerts(asset, features, threshold=None, needed=WINDOWS_NEEDED):
    """Raise one anomaly alert when `needed` consecutive windows are anomalous."""
    flags = [is_anomalous(feature.anomaly_score, threshold) for feature in features]
    ends = [feature.window_end for feature in features]

    return [
        new_alert(asset.asset_id, "anomaly", "anomaly_score", features[i].window_end)
        for i in find_runs(flags, needed, ends)
    ]


def placeholder_scorer(feature, baseline_rms=3.0, scale=6.0):
    """STAND-IN ONLY (not an isolation forest): 0 at baseline, 1 at baseline+scale."""
    if feature.vibration_rms is None:
        return None
    score = (feature.vibration_rms - baseline_rms) / scale
    return round(min(1.0, max(0.0, score)), 3)


def attach_scores(features, scorer=placeholder_scorer):
    """Fill feature.anomaly_score using any scorer function."""
    for feature in features:
        feature.anomaly_score = scorer(feature)
    return features
