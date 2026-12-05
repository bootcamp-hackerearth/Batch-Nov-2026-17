"""Interactive CLI for the Condition Monitoring system (MFG-CP-05).

Run from inside the condition-monitoring/ folder:

    python main.py            # interactive menu
    python main.py --demo     # run a scripted end-to-end demo, then exit

Everything is held in memory (no DB, no API), exactly like the modules it uses.
The CLI has its own clock ("now") so you can simulate days of data in seconds.
"""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Optional

from budget.false_alarms import (
    count_weekly_false_alarms,
    create_review_task,
    effective_anomaly_threshold,
)
from config import ANOMALY_SCORE, FALSE_ALARM_BUDGET_WEEK
from detection.anomaly import check_anomaly_windows, score_window
from detection.health import check_sensor_silent, check_sensor_stuck
from detection.thresholds import check_temperature_threshold, check_vibration_threshold
from entities import Alert, Asset, FailureEvent, Reading, Sensor, WindowFeature
from features.windows import (
    STEP,
    WINDOW,
    FeatureStore,
    compute_and_store,
    latest_window_end,
)
from ingest.readings import INDICATORS, ReadingStore
from ingest.validity import validate_reading
from models.evaluate import evaluate
from workorders.create import create_corrective_work_order

MIN_TRAIN_DAYS = 14
FEATURE_COLS = (
    "vibration_rms", "vibration_peak", "vibration_kurtosis",
    "temperature_mean", "temperature_slope", "current_mean",
)
SENSOR_SUFFIX = {"vibration_rms": "VIB", "temperature": "TMP", "current": "CUR"}
UNITS = {"vibration_rms": "mm/s", "temperature": "deg C", "current": "A"}
OPEN_STATUSES = ("new", "confirmed")

SCENARIOS = {
    "1": ("healthy", "Healthy operation"),
    "2": ("drift", "Early drift (below thresholds, anomaly model should notice)"),
    "3": ("vibration_fault", "Bearing fault: high vibration"),
    "4": ("overheat", "Overheating bearing"),
    "5": ("stuck", "Stuck vibration sensor (constant value)"),
    "6": ("silent", "Silent sensors (no data, clock moves on)"),
}


# --------------------------------------------------------------------------- state
@dataclass
class State:
    readings: ReadingStore = field(default_factory=ReadingStore)
    features: FeatureStore = field(default_factory=FeatureStore)
    assets: dict[str, Asset] = field(default_factory=dict)
    models: dict[str, object] = field(default_factory=dict)
    alerts: list[Alert] = field(default_factory=list)
    work_orders: list[dict] = field(default_factory=list)
    failures: list[FailureEvent] = field(default_factory=list)
    checked_until: dict[str, datetime] = field(default_factory=dict)
    now: datetime = field(default_factory=lambda: datetime.now(timezone.utc).replace(second=0, microsecond=0))
    rng: random.Random = field(default_factory=lambda: random.Random(42))


def fmt(ts: Optional[datetime]) -> str:
    return ts.strftime("%Y-%m-%d %H:%M") if ts else "-"


def sensor_id(asset_id: str, indicator: str) -> str:
    return f"{asset_id}-{SENSOR_SUFFIX[indicator]}"


# --------------------------------------------------------------------------- input helpers
def ask(prompt: str, default: Optional[str] = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    try:
        raw = input(f"{prompt}{suffix}: ").strip()
    except EOFError:
        print()
        raise SystemExit(0)
    return raw if raw else (default or "")


def ask_float(prompt: str, default: Optional[float] = None) -> Optional[float]:
    while True:
        raw = ask(prompt, None if default is None else str(default))
        try:
            return float(raw)
        except ValueError:
            print("  Please enter a number.")


def ask_int(prompt: str, default: int) -> int:
    while True:
        raw = ask(prompt, str(default))
        try:
            return int(raw)
        except ValueError:
            print("  Please enter a whole number.")


def ask_yes(prompt: str, default: bool = False) -> bool:
    raw = ask(f"{prompt} (y/n)", "y" if default else "n").lower()
    return raw.startswith("y")


def pick_asset(s: State, prompt: str = "Asset") -> Optional[Asset]:
    if not s.assets:
        print("  No assets yet. Add one first (menu 1).")
        return None
    ids = list(s.assets)
    if len(ids) == 1:
        return s.assets[ids[0]]
    for i, aid in enumerate(ids, 1):
        a = s.assets[aid]
        print(f"  {i}. {aid} - {a.name} ({a.asset_class}, criticality {a.criticality})")
    raw = ask(f"{prompt} (number or id)")
    if raw.isdigit() and 1 <= int(raw) <= len(ids):
        return s.assets[ids[int(raw) - 1]]
    if raw in s.assets:
        return s.assets[raw]
    print("  Not a valid asset.")
    return None


def pick_alert(s: State, statuses: Optional[tuple[str, ...]] = None) -> Optional[Alert]:
    pool = [a for a in s.alerts if statuses is None or a.status in statuses]
    if not pool:
        print("  No matching alerts.")
        return None
    for i, a in enumerate(pool, 1):
        print(f"  {i}. {a.alert_id[:8]}  {a.asset_id:<10} {a.alert_type:<14} {a.indicator:<14} {fmt(a.raised_at)}  [{a.status}]")
    raw = ask("Alert number")
    if raw.isdigit() and 1 <= int(raw) <= len(pool):
        return pool[int(raw) - 1]
    print("  Not a valid alert.")
    return None


# --------------------------------------------------------------------------- assets & readings
def add_asset(s: State) -> None:
    aid = ask("Asset id (e.g. PUMP-1)").upper()
    if not aid:
        return
    if aid in s.assets:
        print("  That asset already exists.")
        return
    name = ask("Name", aid)
    cls = ask("Vibration class (I or II)", "II")
    cls = "Class " + cls.upper().replace("CLASS", "").strip()
    if cls not in ("Class I", "Class II"):
        print("  Class must be I or II.")
        return
    crit = ask("Criticality (A, B or C)", "B").upper()
    if crit not in ("A", "B", "C"):
        print("  Criticality must be A, B or C.")
        return
    asset = Asset(aid, name, cls, crit)
    s.assets[aid] = asset
    s.readings.register_asset(asset)
    for ind in INDICATORS:
        s.readings.register_sensor(Sensor(sensor_id(aid, ind), aid, ind, UNITS[ind]))
    print(f"  Added {aid} with 3 sensors (vibration, temperature, current).")


def list_assets(s: State) -> None:
    if not s.assets:
        print("  No assets yet.")
        return
    print(f"  Clock: {fmt(s.now)} UTC")
    for a in s.assets.values():
        n = sum(len(s.readings.get_readings(a.asset_id, i)) for i in INDICATORS)
        feats = len(s.features.get(a.asset_id))
        model = "trained" if a.asset_id in s.models else "none"
        print(f"  {a.asset_id:<10} {a.name:<18} {a.asset_class:<9} crit {a.criticality}  "
              f"readings={n}  windows={feats}  anomaly model={model}")


def add_reading(s: State) -> None:
    asset = pick_asset(s)
    if not asset:
        return
    ind = ask("Indicator (vibration_rms / temperature / current)", "vibration_rms")
    if ind not in INDICATORS:
        print(f"  Indicator must be one of {INDICATORS}.")
        return
    value = ask_float(f"Value ({UNITS[ind]})")
    ts_raw = ask("Time as 'YYYY-MM-DD HH:MM' (blank = current clock)")
    try:
        ts = datetime.strptime(ts_raw, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if ts_raw else s.now
    except ValueError:
        print("  Could not read that time.")
        return
    sensor = Sensor(sensor_id(asset.asset_id, ind), asset.asset_id, ind, UNITS[ind])
    r = validate_reading(Reading(sensor.sensor_id, ts, value), sensor)
    stored = s.readings.ingest([r])
    if ts > s.now:
        s.now = ts
    print(f"  {'Stored' if stored else 'Duplicate timestamp, ignored'}; reading is "
          f"{'VALID' if r.valid else 'INVALID (excluded from features and alerts)'}.")


# --------------------------------------------------------------------------- simulation
def _sample(mode: str, rng: random.Random) -> tuple[float, float, float]:
    vib, temp, cur = rng.gauss(2.5, 0.15), rng.gauss(60, 0.8), rng.gauss(12, 0.3)
    if mode == "drift":
        # Early bearing defect: slightly higher levels plus occasional impulses
        # (which raise vibration peak and kurtosis, the classic early-fault signs).
        vib, temp, cur = rng.gauss(3.8, 0.2), rng.gauss(70, 0.8), rng.gauss(14, 0.3)
        if rng.random() < 0.04:
            vib += rng.gauss(4.0, 0.5)
    elif mode == "vibration_fault":
        vib, temp, cur = rng.gauss(8.5, 0.4), rng.gauss(64, 0.8), rng.gauss(12.5, 0.3)
    elif mode == "overheat":
        temp = rng.gauss(92, 0.8)
    elif mode == "stuck":
        vib = 2.5
    return vib, temp, cur


def simulate(s: State, asset: Asset, mode: str, duration: timedelta, every_s: int = 60) -> None:
    """Append `duration` of data after the asset's latest reading (or ending at the clock)."""
    last = [r[-1].ts for r in (s.readings.get_readings(asset.asset_id, i) for i in INDICATORS) if r]
    start = max(last) if last else s.now - duration
    end = start + duration
    if mode != "silent":
        batch: list[Reading] = []
        t = start + timedelta(seconds=every_s)
        while t <= end:
            vals = dict(zip(INDICATORS, _sample(mode, s.rng)))
            for ind in INDICATORS:
                sensor = Sensor(sensor_id(asset.asset_id, ind), asset.asset_id, ind, UNITS[ind])
                batch.append(validate_reading(Reading(sensor.sensor_id, t, vals[ind]), sensor))
            t += timedelta(seconds=every_s)
        s.readings.ingest(batch)
    s.now = max(s.now, end)
    print(f"  Simulated '{mode}' for {duration}; clock is now {fmt(s.now)} UTC.")


def simulate_menu(s: State) -> None:
    asset = pick_asset(s)
    if not asset:
        return
    for k, (_, label) in SCENARIOS.items():
        print(f"  {k}. {label}")
    choice = ask("Scenario", "1")
    if choice not in SCENARIOS:
        print("  Unknown scenario.")
        return
    mode = SCENARIOS[choice][0]
    default_hours = 24 * 14 if mode == "healthy" else 2
    unit_hint = "hours (healthy default = 14 days)" if mode == "healthy" else "hours"
    hours = ask_int(f"Duration in {unit_hint}", default_hours)
    simulate(s, asset, mode, timedelta(hours=hours))


# --------------------------------------------------------------------------- anomaly model
def _vector(w: WindowFeature) -> Optional[list[float]]:
    vals = [getattr(w, c) for c in FEATURE_COLS]
    return None if any(v is None for v in vals) else vals


def ensure_features(s: State, asset: Asset) -> int:
    """Compute any missing 10-minute windows up to the current clock. Returns count added."""
    last_end = latest_window_end(s.now)
    existing = s.features.latest(asset.asset_id, 1)
    if existing:
        first_end = existing[0].window_end + STEP
    else:
        firsts = [r[0].ts for r in (s.readings.get_readings(asset.asset_id, i) for i in INDICATORS) if r]
        if not firsts:
            return 0
        first_end = latest_window_end(min(firsts)) + WINDOW  # first window is a full hour
    if first_end > last_end:
        return 0
    return len(compute_and_store(s.readings, s.features, asset.asset_id, first_end, last_end))


def train_model(s: State, asset: Asset, force: bool = False) -> bool:
    """Train a per-asset IsolationForest on this asset's window features (F-04)."""
    from sklearn.ensemble import IsolationForest  # imported lazily: only needed here

    ensure_features(s, asset)
    rows = [w for w in s.features.get(asset.asset_id) if _vector(w) is not None]
    if len(rows) < 2:
        print("  Not enough complete feature windows yet. Simulate healthy data first.")
        return False
    span = rows[-1].window_end - (rows[0].window_end - WINDOW)  # each window looks back 60 min
    if span < timedelta(days=MIN_TRAIN_DAYS) and not force:
        print(f"  Only {span.days} day(s) of windows; the spec needs at least {MIN_TRAIN_DAYS} days of healthy data.")
        if not ask_yes("  Train anyway?"):
            return False
    model = IsolationForest(n_estimators=200, random_state=42)
    model.fit([_vector(w) for w in rows])
    s.models[asset.asset_id] = model
    # Training windows are history, not live data: mark them as already checked.
    s.checked_until[asset.asset_id] = rows[-1].window_end
    print(f"  Trained anomaly model for {asset.asset_id} on {len(rows)} windows ({span.days} days).")
    return True


def score_new_windows(s: State, asset: Asset) -> None:
    model = s.models.get(asset.asset_id)
    if model is None:
        return
    for w in s.features.get(asset.asset_id):
        vec = _vector(w)
        if w.anomaly_score is None and vec is not None:
            w.anomaly_score = score_window(model, vec)


# --------------------------------------------------------------------------- detection pipeline
def _has_open(s: State, asset_id: str, alert_type: str, indicator: str) -> bool:
    return any(a.asset_id == asset_id and a.alert_type == alert_type
               and a.indicator == indicator and a.status in OPEN_STATUSES for a in s.alerts)


def run_pipeline(s: State) -> list[Alert]:
    """Compute windows, score them, then replay threshold/anomaly rules over each new window."""
    new_alerts: list[Alert] = []
    for asset in s.assets.values():
        added = ensure_features(s, asset)
        score_new_windows(s, asset)
        done = s.checked_until.get(asset.asset_id)
        replay = FeatureStore()
        for w in s.features.get(asset.asset_id):
            replay.add(w)
            if done is not None and w.window_end <= done:
                continue
            found: list[Optional[Alert]] = [
                check_vibration_threshold(asset, replay),
                check_temperature_threshold(asset, replay),
            ]
            if asset.asset_id in s.models:
                thr = effective_anomaly_threshold(s.alerts, asset.asset_id, w.window_end, ANOMALY_SCORE)
                found.append(check_anomaly_windows(
                    asset.asset_id, replay.latest(asset.asset_id, 3), thr,
                    has_open_anomaly_alert=_has_open(s, asset.asset_id, "anomaly", "anomaly_score")))
            for alert in found:
                if alert and not _has_open(s, alert.asset_id, alert.alert_type, alert.indicator):
                    s.alerts.append(alert)
                    new_alerts.append(alert)
        rows = s.features.latest(asset.asset_id, 1)
        if rows:
            s.checked_until[asset.asset_id] = rows[-1].window_end
        new_alerts.extend(check_sensor_health(s, asset))
        if added:
            print(f"  {asset.asset_id}: computed {added} new window(s).")
    return new_alerts


def check_sensor_health(s: State, asset: Asset) -> list[Alert]:
    out: list[Alert] = []
    for ind in INDICATORS:
        sensor = Sensor(sensor_id(asset.asset_id, ind), asset.asset_id, ind, UNITS[ind])
        recent = s.readings.get_readings(asset.asset_id, ind, s.now - timedelta(hours=3), s.now)
        for alert in (check_sensor_silent(sensor, recent, s.now), check_sensor_stuck(sensor, recent)):
            if alert and not _has_open(s, alert.asset_id, alert.alert_type, alert.indicator):
                s.alerts.append(alert)
                out.append(alert)
    return out


def run_pipeline_menu(s: State) -> None:
    if not s.assets:
        print("  No assets yet.")
        return
    new = run_pipeline(s)
    if not new:
        print("  Detection run complete: no new alerts.")
        return
    print(f"  Detection run complete: {len(new)} new alert(s):")
    for a in new:
        print(f"    - {a.asset_id}: {a.alert_type} on {a.indicator} at {fmt(a.raised_at)}")
    print("  Review them with menu 7, then create work orders with menu 8.")


# --------------------------------------------------------------------------- alerts, work orders
def view_alerts(s: State) -> None:
    if not s.alerts:
        print("  No alerts yet.")
        return
    for a in s.alerts:
        wo = f"  WO={a.work_order_id}" if a.work_order_id else ""
        print(f"  {a.alert_id[:8]}  {a.asset_id:<10} {a.alert_type:<14} {a.indicator:<14} {fmt(a.raised_at)}  [{a.status}]{wo}")


def review_alert(s: State) -> None:
    alert = pick_alert(s, ("new",))
    if not alert:
        return

    while True:
        choice = ask("Mark as (c)onfirmed or (f)alse alarm", "c").strip().lower()
        if choice in ("c", "f"):
            break
        print("  Please enter 'c' (confirmed) or 'f' (false alarm).")

    alert.status = "confirmed" if choice == "c" else "false_alarm"
    alert.reviewed_by = ask("Your name", "engineer")
    print(f"  Alert {alert.alert_id[:8]} marked {alert.status}.")
    if alert.status == "false_alarm":
        show_budget_for(s, alert.asset_id)


def make_work_order(s: State) -> None:
    alert = pick_alert(s, ("confirmed",))
    if not alert:
        return
    if alert.work_order_id:
        print(f"  Alert already has work order {alert.work_order_id}.")
        return
    crit = s.assets[alert.asset_id].criticality
    wo = create_corrective_work_order(alert, crit, created_at=s.now)
    if wo is None:
        print("  Only confirmed alerts create work orders.")
        return
    wo["recommended_check"] = {
        "vibration_rms": "Inspect bearing and shaft alignment; check lubrication.",
        "temperature": "Check cooling, lubrication and bearing wear.",
        "anomaly_score": "Full condition inspection; compare to healthy baseline.",
    }.get(alert.indicator, "Inspect the sensor and cabling.")
    wo["trend_chart_ref"] = f"trend/{alert.asset_id}/{alert.indicator}/{fmt(alert.raised_at).replace(' ', 'T')}"
    s.work_orders.append(wo)
    print(f"  Created {wo['work_order_id']} for {wo['asset_id']} ({wo['indicator']}), "
          f"criticality {wo['criticality']}, due {fmt(wo['due_by'])} UTC.")
    print(f"  Recommended check: {wo['recommended_check']}")
    print(f"  Trend chart ref:   {wo['trend_chart_ref']}")


def list_work_orders(s: State) -> None:
    if not s.work_orders:
        print("  No work orders yet.")
    for wo in s.work_orders:
        print(f"  {wo['work_order_id']}  {wo['asset_id']:<10} {wo['indicator']:<14} "
              f"crit {wo['criticality']}  due {fmt(wo['due_by'])}  [{wo['status']}]")


# --------------------------------------------------------------------------- false alarm budget
def show_budget_for(s: State, asset_id: str) -> None:
    n = count_weekly_false_alarms(s.alerts, asset_id, s.now)
    thr = effective_anomaly_threshold(s.alerts, asset_id, s.now, ANOMALY_SCORE)
    print(f"  {asset_id}: {n} false alarm(s) in last 7 days (budget {FALSE_ALARM_BUDGET_WEEK}); "
          f"anomaly threshold now {thr:.2f}")
    task = create_review_task(s.alerts, asset_id, s.now)
    if task:
        print(f"  REVIEW TASK CREATED: {task['reason']} ({task['task_type']}, {task['status']})")


def show_budget(s: State) -> None:
    for aid in s.assets:
        show_budget_for(s, aid)
    if not s.assets:
        print("  No assets yet.")


# --------------------------------------------------------------------------- failures & evaluation
def record_failure(s: State) -> None:
    asset = pick_asset(s)
    if not asset:
        return
    ts_raw = ask("Failure time 'YYYY-MM-DD HH:MM' (blank = current clock)")
    try:
        ts = datetime.strptime(ts_raw, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if ts_raw else s.now
    except ValueError:
        print("  Could not read that time.")
        return
    mode = ask("Failure mode", "bearing_failure")
    s.failures.append(FailureEvent(f"F-{len(s.failures) + 1:03d}", asset.asset_id, ts, mode))
    print(f"  Recorded failure of {asset.asset_id} at {fmt(ts)} UTC.")


def evaluate_menu(s: State) -> None:
    if not s.failures:
        print("  No failures recorded (menu 12). Evaluation needs labelled failures.")
        return
    failures = [(f.asset_id, f.failed_at) for f in s.failures]
    groups = {
        "All detectors": [a for a in s.alerts if a.alert_type in ("threshold", "anomaly")],
        "Threshold baseline": [a for a in s.alerts if a.alert_type == "threshold"],
        "Anomaly model": [a for a in s.alerts if a.alert_type == "anomaly"],
    }
    print(f"  {'Detector':<20}{'alerts':>7}{'precision':>11}{'recall':>9}{'median lead (h)':>17}")
    for name, alerts in groups.items():
        m = evaluate([(a.asset_id, a.raised_at) for a in alerts], failures)
        p = "-" if m["precision"] is None else f"{m['precision']:.2f}"
        r = "-" if m["recall"] is None else f"{m['recall']:.2f}"
        lead = "-" if m["median_lead_hours"] is None else f"{m['median_lead_hours']:.1f}"
        print(f"  {name:<20}{len(alerts):>7}{p:>11}{r:>9}{lead:>17}")


# --------------------------------------------------------------------------- misc views
def show_features(s: State) -> None:
    asset = pick_asset(s)
    if not asset:
        return
    ensure_features(s, asset)
    score_new_windows(s, asset)
    rows = s.features.latest(asset.asset_id, 6)
    if not rows:
        print("  No windows yet. Simulate data first (menu 4).")
        return

    def f(v, nd=2):
        return "-" if v is None else f"{v:.{nd}f}"

    print(f"  {'window_end':<17}{'vib_rms':>8}{'peak':>7}{'kurt':>6}{'temp':>7}{'slope':>7}{'curr':>7}{'score':>7}")
    for w in rows:
        print(f"  {fmt(w.window_end):<17}{f(w.vibration_rms):>8}{f(w.vibration_peak):>7}{f(w.vibration_kurtosis):>6}"
              f"{f(w.temperature_mean, 1):>7}{f(w.temperature_slope):>7}{f(w.current_mean):>7}{f(w.anomaly_score):>7}")


def clock_menu(s: State) -> None:
    print(f"  Clock is {fmt(s.now)} UTC.")
    hours = ask_int("Advance by how many hours (0 = no change)", 0)
    s.now += timedelta(hours=hours)
    if hours:
        print(f"  Clock is now {fmt(s.now)} UTC. (No data is generated: sensors may go silent.)")


# --------------------------------------------------------------------------- demo
def run_demo(s: State) -> None:
    print("\n--- DEMO: Pump 1 goes from healthy to a bearing fault ---")
    asset = Asset("PUMP-1", "Pump 1", "Class II", "A")
    s.assets[asset.asset_id] = asset
    s.readings.register_asset(asset)
    for ind in INDICATORS:
        s.readings.register_sensor(Sensor(sensor_id(asset.asset_id, ind), asset.asset_id, ind, UNITS[ind]))

    print("\n1) 14 days of healthy data, then train the anomaly model")
    simulate(s, asset, "healthy", timedelta(days=14))
    train_model(s, asset, force=True)

    print("\n2) Early drift for 3 hours (below the 7.1 mm/s limit)")
    simulate(s, asset, "drift", timedelta(hours=3))
    for a in run_pipeline(s):
        print(f"   NEW ALERT: {a.alert_type} / {a.indicator} at {fmt(a.raised_at)}")

    print("\n3) Bearing fault: 3 hours of high vibration")
    simulate(s, asset, "vibration_fault", timedelta(hours=3))
    for a in run_pipeline(s):
        print(f"   NEW ALERT: {a.alert_type} / {a.indicator} at {fmt(a.raised_at)}")

    print("\n4) Confirm the vibration alert and create a work order")
    vib = next((a for a in s.alerts if a.alert_type == "threshold"), None)
    if vib:
        vib.status, vib.reviewed_by = "confirmed", "demo"
        wo = create_corrective_work_order(vib, asset.criticality, created_at=s.now)
        s.work_orders.append(wo)
        print(f"   {wo['work_order_id']} due {fmt(wo['due_by'])} UTC (criticality {wo['criticality']}: 24 h)")

    print("\n5) Pump fails 6 hours later; evaluate the detectors")
    s.failures.append(FailureEvent("F-001", asset.asset_id, s.now + timedelta(hours=6), "bearing_failure"))
    evaluate_menu(s)
    print("\n--- end of demo; you can keep exploring from the menu ---\n")


# --------------------------------------------------------------------------- menu loop
MENU = """
==== Condition Monitoring (MFG-CP-05) ====
  1  Add asset              9  Sensor health check
  2  List assets            10 Train anomaly model
  3  Add a reading          11 False alarm budget
  4  Simulate data          12 Record a failure
  5  Run detection          13 Evaluate detectors
  6  View alerts            14 Show latest feature windows
  7  Review an alert        15 Advance clock
  8  Create work order      16 List work orders
  D  Run demo               0  Exit
"""


def sensor_health_menu(s: State) -> None:
    if not s.assets:
        print("  No assets yet.")
        return
    new = []
    for asset in s.assets.values():
        new.extend(check_sensor_health(s, asset))
    if new:
        for a in new:
            print(f"  {a.asset_id}: {a.alert_type} on {a.indicator}")
    else:
        print("  All sensors reporting normally.")


def train_menu(s: State) -> None:
    asset = pick_asset(s)
    if asset:
        train_model(s, asset)


ACTIONS = {
    "1": add_asset, "2": list_assets, "3": add_reading, "4": simulate_menu,
    "5": run_pipeline_menu, "6": view_alerts, "7": review_alert, "8": make_work_order,
    "9": sensor_health_menu, "10": train_menu, "11": show_budget, "12": record_failure,
    "13": evaluate_menu, "14": show_features, "15": clock_menu, "16": list_work_orders,
    "D": run_demo,
}


def main() -> None:
    state = State()
    if "--demo" in sys.argv:
        run_demo(state)
        return
    print("Condition Monitoring CLI. All data lives in memory; nothing is saved when you exit.")
    print("Tip: type D for a guided demo.")
    while True:
        print(MENU)
        choice = ask("Choose").upper()
        if choice in ("0", "Q", "EXIT"):
            print("Goodbye.")
            return
        action = ACTIONS.get(choice)
        if action is None:
            print("  Unknown option.")
            continue
        try:
            action(state)
        except (ValueError, KeyError) as exc:
            print(f"  Error: {exc}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Goodbye.")