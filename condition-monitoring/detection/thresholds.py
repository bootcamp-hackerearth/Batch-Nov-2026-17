"""F-03 Threshold alerts: vibration.

Pure decision logic plus a thin helper over the in-memory FeatureStore:
no DB, no API, no clock (raised_at is the newest window_end).

Alert when vibration_rms exceeds the asset-class limit for 3 consecutive
10-minute windows (Class II: 7.1 mm/s, Class I: 4.5 mm/s).
"""
from __future__ import annotations

import uuid
from typing import Optional, Sequence

from config import VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II
from entities import Alert, Asset, WindowFeature
from features.windows import STEP, FeatureStore

CONSECUTIVE_WINDOWS = 3


def vibration_limit(asset_class: str) -> float:
    """Limit in mm/s for 'Class I' / 'Class II' (also accepts 'I', 'II', '1', '2')."""
    key = asset_class.strip().lower().removeprefix("class").strip()
    if key in ("i", "1"):
        return VIB_LIMIT_CLASS_I
    if key in ("ii", "2"):
        return VIB_LIMIT_CLASS_II
    raise ValueError(f"unknown asset class for vibration limit: {asset_class!r}")


def should_raise_vibration_alert(recent: Sequence[WindowFeature], limit: float,
                                 windows: int = CONSECUTIVE_WINDOWS) -> bool:
    """True if the last 3 windows are back-to-back (10 min apart) and all exceed limit.

    recent: one asset's WindowFeatures, oldest first. A window with no
    vibration_rms never counts as exceeding the limit.
    """
    last = list(recent[-windows:])
    if len(last) < windows:
        return False
    if any(b.window_end - a.window_end != STEP for a, b in zip(last, last[1:])):
        return False
    return all(w.vibration_rms is not None and w.vibration_rms > limit for w in last)


def check_vibration_threshold(asset: Asset, features: FeatureStore) -> Optional[Alert]:
    """Evaluate the asset's latest windows; return a new 'threshold' Alert or None."""
    recent = features.latest(asset.asset_id, CONSECUTIVE_WINDOWS)
    if not should_raise_vibration_alert(recent, vibration_limit(asset.asset_class)):
        return None
    return Alert(
        alert_id=str(uuid.uuid4()),
        asset_id=asset.asset_id,
        alert_type="threshold",
        indicator="vibration_rms",
        raised_at=recent[-1].window_end,
        status="new",
    )