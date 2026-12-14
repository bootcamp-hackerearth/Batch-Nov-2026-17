"""Menu-driven CLI for MFG-CP-05 Predictive Maintenance & Condition Monitoring."""

from dataclasses import asdict
from argparse import ArgumentParser
from datetime import datetime, timedelta
from statistics import mean
from uuid import uuid4
import math

from budget.false_alarms import count_false_alarms, threshold_for_asset
from config import FALSE_ALARM_BUDGET_WEEK, ANOMALY_SCORE, DATA_FILES, TEMP_LIMIT_C, VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II
from detection.anomaly import calculate_anomaly_score, is_anomalous
from detection.replay import replay
from detection.health import (
    check_sensor_health,
    has_recovered_for_24_hours,
)
from detection.thresholds import has_three_consecutive, threshold_conditions
from evaluation.metrics import evaluate_alerts
from features.windows import arrival_buckets_complete, calculate_window_features
from ingest.readings import ingest_readings
from models.entities import Asset, Reading, Sensor
from models.train import baseline_at
from storage import StorageError, load_records, save_records
from workorders.create import create_work_order

"""Registering a sensor to asset"""

INDICATORS = {"1": ("vibration_rms", "mm/s"), "2": ("temperature", "°C"), "3": ("current", "A")}


def _now() -> datetime:
    return datetime.now().replace(microsecond=0)


def _prompt(label: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or (default if default is not None else "")


def _find_asset(asset_id: str) -> dict | None:
    return next((a for a in load_records("assets") if a["asset_id"].lower() == asset_id.lower()), None)


def _print_assets() -> None:
    assets = load_records("assets")
    if not assets:
        print("No assets registered.")
        return
    for asset in assets:
        print(f"{asset['asset_id']} | {asset['name']} | Class {asset.get('class', 'II')} | Criticality {asset.get('criticality', 'C')}")


def load_demo_data() -> None:
    """Load repeatable sample machines, sensors, readings and one labelled failure."""
    if any(load_records(key) for key in DATA_FILES):
        print("Sample loading requires empty data collections. Back up existing data first.")
        return
    now = (_now() - timedelta(days=2)).replace(second=0, minute=0)
    assets = [
        {"asset_id": "M-100", "name": "Main Motor", "class": "II", "criticality": "A", "installed_on": "2024-01-10",
         "sensors": [{"sensor_id": "S-101", "indicator": "vibration_rms", "unit": "mm/s"}, {"sensor_id": "S-102", "indicator": "temperature", "unit": "°C"}, {"sensor_id": "S-103", "indicator": "current", "unit": "A"}]},
        {"asset_id": "M-200", "name": "Cooling Pump", "class": "I", "criticality": "B", "installed_on": "2023-08-15",
         "sensors": [{"sensor_id": "S-201", "indicator": "vibration_rms", "unit": "mm/s"}, {"sensor_id": "S-202", "indicator": "temperature", "unit": "°C"}, {"sensor_id": "S-203", "indicator": "current", "unit": "A"}]},
    ]
    save_records("assets", assets)
    readings = []
    for second in range(4801):
        timestamp = (now - timedelta(seconds=4800-second)).isoformat()
        readings.extend([
            Reading("S-101", "M-100", "vibration_rms", timestamp, 7.8),
            Reading("S-102", "M-100", "temperature", timestamp, 88.0),
            Reading("S-103", "M-100", "current", timestamp, 12.0),
            Reading("S-201", "M-200", "vibration_rms", timestamp, 2.5),
            Reading("S-202", "M-200", "temperature", timestamp, 60.0),
            Reading("S-203", "M-200", "current", timestamp, 8.0),
        ])
    readings.append(Reading("S-101", "M-100", "vibration_rms", (now + timedelta(seconds=1)).isoformat(), -1.0))
    accepted, invalid = ingest_readings(readings)
    failures = load_records("failures")
    failures.append({"failure_id": str(uuid4()), "asset_id": "M-100", "failed_at": (now + timedelta(days=1)).isoformat(), "failure_mode": "bearing"})
    save_records("failures", failures)
    print(f"Demo data loaded: {accepted} valid readings and {invalid} invalid reading(s).")


def add_asset() -> None:
    assets = load_records("assets")
    asset_id = _prompt("Asset ID")
    if not asset_id or _find_asset(asset_id):
        print("Asset ID is required and must be unique.")
        return
    name = _prompt("Asset name")
    machine_class = _prompt("Machine class (I/II)", "II").upper()
    criticality = _prompt("Criticality (A/B/C)", "C").upper()
    if not name or machine_class not in {"I", "II"} or criticality not in {"A", "B", "C"}:
        print("Invalid asset details. Class must be I/II and criticality A/B/C.")
        return
    installed_on = _prompt("Installed date YYYY-MM-DD", _now().date().isoformat())
    try:
        parsed_date = datetime.strptime(installed_on, "%Y-%m-%d")
        if parsed_date.date().isoformat() != installed_on:
            raise ValueError
    except ValueError:
        print("Invalid installation date. Use a valid YYYY-MM-DD date.")
        return
    asset = Asset(asset_id, name, machine_class, criticality, installed_on)
    assets.append({"asset_id": asset.asset_id, "name": asset.name, "class": asset.machine_class,
                   "criticality": asset.criticality, "installed_on": asset.installed_on, "sensors": []})
    save_records("assets", assets)
    print(f"Asset added: {asset}")


def add_sensor() -> None:
    asset = _find_asset(_prompt("Asset ID"))
    if not asset:
        print("Asset not found. Add the asset first.")
        return
    sensor_id = _prompt("Sensor ID")
    if any(s["sensor_id"].lower() == sensor_id.lower() for a in load_records("assets") for s in a.get("sensors", [])):
        print("Sensor ID already exists.")
        return
    print("1. Vibration RMS  2. Bearing temperature  3. Motor current")
    indicator, unit = INDICATORS.get(_prompt("Indicator option"), (None, None))
    if not sensor_id or not indicator:
        print("Invalid sensor details.")
        return
    sensor = Sensor(sensor_id, asset["asset_id"], indicator, unit)
    assets = load_records("assets")
    target = next(a for a in assets if a["asset_id"] == asset["asset_id"])
    target.setdefault("sensors", []).append({"sensor_id": sensor.sensor_id, "indicator": sensor.indicator, "unit": sensor.unit, "registered_at": _now().isoformat()})
    save_records("assets", assets)
    print(f"Sensor {sensor.sensor_id} added to {asset['asset_id']} ({sensor.indicator}, {sensor.unit}).")


def add_readings() -> None:
    sensor_id = _prompt("Sensor ID")
    asset = next((a for a in load_records("assets") if any(s["sensor_id"] == sensor_id for s in a.get("sensors", []))), None)
    if not asset:
        print("Sensor not found. Add the asset and sensor first.")
        return
    sensor = next(s for s in asset["sensors"] if s["sensor_id"] == sensor_id)
    try:
        value = float(_prompt(f"Reading value ({sensor['unit']})"))
    except ValueError:
        print("Enter a numeric reading.")
        return
    if not math.isfinite(value):
        print("Invalid reading. Enter a finite numeric value.")
        return
    try:
        accepted, invalid = ingest_readings([Reading(sensor_id, asset["asset_id"], sensor["indicator"], _prompt("Timestamp ISO format", _now().isoformat()), value)])
    except ValueError as error:
        print(error)
        return
    if accepted == 0 and invalid == 0:
        print("Duplicate reading ignored; existing record unchanged.")
        return
    print(f"Reading stored. Valid: {accepted}; invalid: {invalid}. Invalid readings remain stored but are excluded from analysis.")


def _asset_windows(asset: dict) -> list:
    """Build a feature record every 10 minutes from the preceding 60 minutes."""
    raw = [r for r in load_records("readings") if r["asset_id"] == asset["asset_id"] and datetime.fromisoformat(r['ts']) <= _now()]
    raw_parsed = [(datetime.fromisoformat(r['ts']), r) for r in raw]
    rows = [r for r in raw if r.get('valid', True)]
    parsed = [(datetime.fromisoformat(row["ts"]), row) for row in rows]
    parsed.sort(key=lambda item: item[0])
    if not parsed:
        return []
    first = parsed[0][0]
    end = first.replace(second=0, microsecond=0, minute=(first.minute//10)*10) + timedelta(hours=1)
    if end < first + timedelta(hours=1):
        end += timedelta(minutes=10)
    features = []
    while end <= parsed[-1][0]:
        window_rows = [row for stamp, row in parsed if end-timedelta(hours=1) < stamp <= end]
        # Require received samples throughout the hour at the specified 1 Hz.
        # Invalid samples establish arrival coverage, but never enter features.
        start = end - timedelta(hours=1)
        arrivals = {k: [] for k in ('vibration_rms', 'temperature', 'current')}
        for stamp, row in raw_parsed:
            if start < stamp <= end and row['indicator'] in arrivals:
                arrivals[row['indicator']].append(stamp)
        if arrival_buckets_complete(arrivals, start, end) and {r['indicator'] for r in window_rows} >= set(arrivals):
            feature = calculate_window_features(asset['asset_id'], window_rows)
            feature.window_end = end.isoformat()
            features.append(feature)
        end += timedelta(minutes=10)
    return features


def analyse_assets() -> None:
    assets, alerts = load_records("assets"), load_records("alerts")
    reviews = load_records("reviews")
    stored = {(w['asset_id'], w['window_end']): w for w in load_records('windows')}
    created = 0
    for asset in assets:
        aid = asset['asset_id']
        threshold, expiry = threshold_for_asset(alerts, aid, baseline_at(_now()), _now())
        if expiry and not any(r['asset_id']==aid and 'expires_at' in r and datetime.fromisoformat(r['expires_at']) > _now() for r in reviews):
            reviews.append({'asset_id':aid,'created_at':(datetime.fromisoformat(expiry)-timedelta(days=7)).isoformat(),'expires_at':expiry,'threshold':threshold})
        features = _asset_windows(asset)
        for feature in features:
            stored[(aid,feature.window_end)] = {**asdict(feature),'anomaly_score':calculate_anomaly_score(feature,asset['class'])}
        def limit_at(stamp):
            return min(1.0, baseline_at(stamp) + (0.05 if any(r['asset_id']==aid and 'expires_at' in r and datetime.fromisoformat(r['created_at']) <= stamp < datetime.fromisoformat(r['expires_at']) for r in reviews) else 0.0))
        before = len(alerts)
        replay(features, asset, alerts, limit_at)
        created += len(alerts)-before
    save_records('windows',list(stored.values()))
    save_records('reviews',reviews)
    save_records('alerts',alerts)
    print(f'Analysis complete. New condition alerts: {created}.')


def show_windows() -> None:
    found = False
    for asset in load_records("assets"):
        for feature in _asset_windows(asset):
            found = True
            print(f"{asset['asset_id']} | {feature.window_end} | vibration mean={feature.vibration_rms:.2f}, peak={feature.vibration_peak:.2f}, kurtosis={feature.vibration_kurtosis:.2f} | temperature mean={feature.temperature_mean:.2f}, slope={feature.temperature_slope:.2f} °C/hr | current mean={feature.current_mean:.2f}")
    if not found:
        print("No valid readings available to calculate feature windows.")


def show_alerts() -> None:
    alerts = load_records("alerts")
    if not alerts:
        print("No alerts found.")
        return
    for a in alerts:
        print(f"{a['alert_id']} | {a['asset_id']} | {a['type']} | {a['indicator']} | {a['raised_at']} | {a['status']}")



def check_health() -> None:
    readings = load_records("readings")
    assets = load_records("assets")
    alerts = load_records("alerts")

    sensors = {}
    sensor_details = {}

    # Collect registered sensors and their asset details
    for asset in assets:
        for sensor in asset.get("sensors", []):
            sensor_id = sensor["sensor_id"]
            sensors[sensor_id] = []
            sensor_details[sensor_id] = {
                "asset_id": asset["asset_id"],
                "indicator": sensor["indicator"],
                "registered_at": sensor.get("registered_at")
            }

    # Group readings by sensor
    for reading in readings:
        sensor_id = reading["sensor_id"]
        sensors.setdefault(sensor_id, []).append(reading)

        sensor_details.setdefault(sensor_id, {
            "asset_id": reading["asset_id"],
            "indicator": reading.get("indicator", "unknown")
        })

    if not sensors:
        print("No registered sensors found.")
        return

    now = _now()

    for sensor_id, sensor_readings in sensors.items():
        registered_at = sensor_details[sensor_id].get("registered_at")
        if registered_at:
            registered_at = datetime.fromisoformat(registered_at)
        issues = check_sensor_health(sensor_readings, now, registered_at)
        if issues:
            status = ", ".join(issues)
        elif not any(datetime.fromisoformat(r["ts"]) <= now and r.get("valid", True)
                     for r in sensor_readings):
            status = "awaiting valid readings"
        else:
            status = "healthy"
        print(f"{sensor_id}: {status}")

        # Automatically close recovered sensor health alerts.
        if status == "healthy":
            for alert in alerts:

                if (
                    alert.get("sensor_id") == sensor_id
                    and alert.get("type") in {
                        "sensor_silent",
                        "sensor_stuck",
                    }
                    and alert.get("status") == "new"
                ):

                    raised_at = datetime.fromisoformat(
                        alert["raised_at"]
                    )

                    if has_recovered_for_24_hours(
                        sensor_readings,
                        raised_at,
                        now,
                    ):
                        alert["status"] = "auto_closed"
                        alert["closed_at"] = now.isoformat()

                        print(
                            f"Alert {alert['alert_id']} "
                            "automatically closed."
                        )
        for issue in issues:
            # Prevent duplicate open alerts
            already_exists = any(
                alert.get("sensor_id") == sensor_id
                and alert.get("type") == issue
                and alert.get("status") in {"new", "confirmed"}
                for alert in alerts
            )

            if not already_exists:
                alerts.append({
                    "alert_id": str(uuid4()),
                    "asset_id": sensor_details[sensor_id]["asset_id"],
                    "sensor_id": sensor_id,
                    "type": issue,
                    "indicator": sensor_details[sensor_id]["indicator"],
                    "raised_at": now.isoformat(),
                    "status": "new",
                    "work_order_id": None,
                    "reviewed_by": None
                })

    # Save alerts permanently
    save_records("alerts", alerts)


def confirm_alert_and_create_order() -> None:
    alerts, assets, orders = load_records("alerts"), load_records("assets"), load_records("work_orders")
    pending = [a for a in alerts if a.get("status") == "new"]
    if not pending:
        print("There are no new condition alerts to confirm.")
        return
    for i, a in enumerate(pending, 1):
        print(f"{i}. {a['alert_id']} | {a['asset_id']} | {a['indicator']}")
    try:
        choice = int(_prompt("Select alert number (0 to cancel)"))
        if choice == 0: return
        if choice < 1: raise ValueError("Invalid selection")
        alert = pending[choice - 1]
    except (ValueError, IndexError):
        print("Invalid alert selection.")
        return
    asset = next((a for a in assets if a["asset_id"] == alert["asset_id"]), None)
    if not asset:
        print("Asset record not found.")
        return
    order = create_work_order(alert, asset)
    alert["confirmed_at"] = order["created_at"]
    alert["status"], alert["work_order_id"] = "confirmed", order["work_order_id"]
    orders.append(order)
    save_records("alerts", alerts); save_records("work_orders", orders)
    print(f"Work order created: {order['work_order_id']} (due {order['due_by']}).")


def mark_false_alarm() -> None:
    alerts = [a for a in load_records("alerts") if a.get("status") == "new"]
    if not alerts:
        print("No new alerts to review."); return
    for i, a in enumerate(alerts, 1): print(f"{i}. {a['alert_id']} | {a['asset_id']} | {a['indicator']}")
    try:
        choice = int(_prompt("Select alert number"))
        if choice < 1: raise ValueError("Invalid selection")
        selected = alerts[choice - 1]
    except (ValueError, IndexError): print("Invalid selection."); return
    selected["reviewed_at"] = _now().isoformat()
    selected["status"] = "false_alarm"; selected["reviewed_by"] = _prompt("Reviewed by", "operator")
    all_alerts = load_records("alerts")
    for a in all_alerts:
        if a["alert_id"] == selected["alert_id"]: a.update(selected)
    save_records("alerts", all_alerts)
    count = count_false_alarms(all_alerts, selected["asset_id"], _now())
    print(f"Alert marked false. False alarms for this asset in the last 7 days: {count} / {FALSE_ALARM_BUDGET_WEEK}.")
    if count > FALSE_ALARM_BUDGET_WEEK:
        reviews = load_records("reviews")
        now = _now()
        if not any(r["asset_id"] == selected["asset_id"] and "expires_at" in r and datetime.fromisoformat(r["expires_at"]) > now for r in reviews):
            threshold, expiry = threshold_for_asset(all_alerts, selected["asset_id"], baseline_at(now), now)
            if expiry:
                reviews.append({"asset_id": selected["asset_id"], "created_at": (datetime.fromisoformat(expiry)-timedelta(days=7)).isoformat(), "expires_at": expiry, "threshold": threshold})
            save_records("reviews", reviews)
        print("Budget exceeded: threshold adjusted and review task recorded.")


def show_work_orders() -> None:
    orders = load_records("work_orders")
    if not orders: print("No work orders found."); return
    for o in orders: print(f"{o['work_order_id']} | {o['asset_id']} | {o['description']} | Due {o['due_by']} | {o['status']}")


def update_work_order() -> None:
    orders = load_records("work_orders")
    if not orders: print("No work orders found."); return
    for i, o in enumerate(orders, 1): print(f"{i}. {o['work_order_id']} | {o['status']}")
    try:
        choice = int(_prompt("Select work order number"))
        if not 1 <= choice <= len(orders): raise ValueError("Invalid selection")
        order = orders[choice - 1]
    except (ValueError, IndexError): print("Invalid selection."); return
    status = _prompt("New status (open/in_progress/completed/cancelled)").lower()
    if status not in {"open", "in_progress", "completed", "cancelled"}: print("Invalid status."); return
    order["status"] = status; order["updated_at"] = _now().isoformat()
    save_records("work_orders", orders); print(f"{order['work_order_id']} updated to {status}.")



def record_failure() -> None:

    asset = _find_asset(_prompt("Asset ID"))
    if not asset:
        print("Asset not found.")
        return
    try:
        stamp = datetime.fromisoformat(_prompt("Failure timestamp ISO format", _now().isoformat()))
        if stamp > _now(): raise ValueError("Future failure")
    except ValueError as error:
        print(error)
        return
    mode = _prompt("Failure mode", "other")
    if mode not in {"bearing", "imbalance", "misalignment", "lubrication", "other"}:
        print("Invalid failure mode.")
        return
    failures = load_records("failures")
    failure = {"failure_id": str(uuid4()), "asset_id": asset["asset_id"], "failed_at": stamp.isoformat(), "failure_mode": mode}
    failures.append(failure)
    save_records("failures", failures)
    if not any(a.get("asset_id")==asset["asset_id"] and a.get("type") in {"threshold","anomaly"} and stamp-timedelta(days=14) <= datetime.fromisoformat(a["raised_at"]) <= stamp for a in load_records("alerts")):
        reviews = load_records("reviews")
        reviews.append({"asset_id":asset["asset_id"],"failure_id":failure["failure_id"],"created_at":_now().isoformat(),"reason":"failure without prior alert"})
        save_records("reviews", reviews)
    print("Failure event recorded for model evaluation.")


def show_evaluation() -> None:
    result = evaluate_alerts(load_records("alerts"), load_records("failures"), asset_classes={a["asset_id"]:a["class"] for a in load_records("assets")})
    print("Median lead hours by class:", result["median_lead_hours_by_class"])
    print("\nMODEL / DETECTOR EVALUATION REPORT\n" + "-" * 38)
    for label, key in [("True alerts", "true_alerts"), ("False alerts", "false_alerts"), ("Detected failures", "detected_failures"), ("Total failures", "total_failures"), ("Precision", "precision"), ("Recall", "recall")]:
        value = result.get(key, 0)
        print(f"{label:22}: {value:.2%}" if key in {"precision", "recall"} else f"{label:22}: {value}")
    print(f"False alarm rate      : {result.get('false_alarm_rate', 0):.2%}")
    print(f"False alarms / asset-week (max): {result.get('false_alarms_per_asset_week', 0)}")
    print(f"Median lead time      : {result.get('median_lead_hours', 0):.2f} hours")
    print(f"Recall at 2/week budget: {result.get('recall_at_budget', 0):.2%}")
    print("Note: this Sprint 1 CLI uses an explainable threshold/rule baseline, not a trained ML model.")


def menu_actions() -> dict[str, tuple[str, callable]]:
    return {
        "1": ("Load sample data", load_demo_data), "2": ("Add new asset", add_asset),
        "3": ("Add sensor to asset", add_sensor), "4": ("Add sensor readings", add_readings),
        "5": ("Analyse sensor readings", analyse_assets), "6": ("View feature windows", show_windows),
        "7": ("View alerts", show_alerts), "8": ("Check sensor health", check_health),
        "9": ("Confirm alert and create work order", confirm_alert_and_create_order),
        "10": ("Mark alert as false alarm", mark_false_alarm), "11": ("View work orders", show_work_orders),
        "12": ("Update work order status", update_work_order), "13": ("Record equipment failure", record_failure),
        "14": ("Generate model evaluation report", show_evaluation),
    }


def run_menu() -> None:
    actions = menu_actions()
    while True:
        print("\n=== MFG-CP-05 | Predictive Maintenance & Condition Monitoring ===")
        for key, (label, _) in actions.items(): print(f"{key:>2}. {label}")
        print(" 0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "0": print("Goodbye."); break
        action = actions.get(choice)
        if action is None: print("Invalid choice. Enter a number from 0 to 14."); continue
        try: action[1]()
        except (StorageError, ValueError, KeyError, OSError) as error: print(f"Could not complete this action: {error}")


def main() -> None:
    parser = ArgumentParser(description="MFG-CP-05 manufacturing condition monitoring CLI")
    parser.add_argument("--demo", action="store_true", help="load demo data, analyse it and show alerts")
    parser.add_argument('--evaluate-thresholds', nargs='+', type=float)
    parser.add_argument('--test-from', type=datetime.fromisoformat)
    parser.add_argument('--test-to', type=datetime.fromisoformat)
    args = parser.parse_args()
    if args.evaluate_thresholds is not None:
        if not args.test_from or not args.test_to or args.test_from >= args.test_to or any(not 0 <= t <= 1 for t in args.evaluate_thresholds):
            parser.error('Supply valid thresholds and test period')
        from models.evaluate import evaluate_candidates
        from models.train import record_evaluated_version
        result = evaluate_candidates(args.evaluate_thresholds, args.test_from, args.test_to)
        print(result)
        if result['candidates'] and result['candidates'][0]['total_failures']:
            baseline = baseline_at(_now())
            candidates = sorted(result['candidates'], key=lambda c: c['threshold'] != baseline)
            for candidate in candidates:
                print(record_evaluated_version(candidate,args.test_from,args.test_to))
        return
    if args.demo:
        load_demo_data(); analyse_assets(); show_alerts()
    else: run_menu()


if __name__ == "__main__":
    main()
