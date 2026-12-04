"""Menu-driven CLI for MFG-CP-05 Predictive Maintenance & Condition Monitoring."""

from argparse import ArgumentParser
from datetime import datetime, timedelta
from statistics import mean
from uuid import uuid4

from budget.false_alarms import count_false_alarms, threshold_for_asset
from config import ANOMALY_SCORE, DATA_FILES, TEMP_LIMIT_C, VIB_LIMIT_CLASS_I, VIB_LIMIT_CLASS_II
from detection.anomaly import calculate_anomaly_score, is_anomalous
from detection.health import check_sensor_health
from detection.thresholds import has_three_consecutive, threshold_conditions
from evaluation.metrics import evaluate_alerts
from features.windows import calculate_window_features
from ingest.readings import ingest_readings
from models.entities import Asset, Reading, Sensor
from storage import StorageError, load_records, save_records
from workorders.create import create_work_order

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
    now = _now()
    assets = [
        {"asset_id": "M-100", "name": "Main Motor", "class": "II", "criticality": "A", "installed_on": "2024-01-10",
         "sensors": [{"sensor_id": "S-101", "indicator": "vibration_rms", "unit": "mm/s"}, {"sensor_id": "S-102", "indicator": "temperature", "unit": "°C"}, {"sensor_id": "S-103", "indicator": "current", "unit": "A"}]},
        {"asset_id": "M-200", "name": "Cooling Pump", "class": "I", "criticality": "B", "installed_on": "2023-08-15",
         "sensors": [{"sensor_id": "S-201", "indicator": "vibration_rms", "unit": "mm/s"}, {"sensor_id": "S-202", "indicator": "temperature", "unit": "°C"}, {"sensor_id": "S-203", "indicator": "current", "unit": "A"}]},
    ]
    save_records("assets", assets)
    readings = []
    for window in range(3):
        timestamp = (now - timedelta(minutes=20 - window * 10)).isoformat()
        readings.extend([
            Reading("S-101", "M-100", "vibration_rms", timestamp, 7.8),
            Reading("S-102", "M-100", "temperature", timestamp, 88.0),
            Reading("S-103", "M-100", "current", timestamp, 12.0),
            Reading("S-201", "M-200", "vibration_rms", timestamp, 2.5),
            Reading("S-202", "M-200", "temperature", timestamp, 60.0),
            Reading("S-203", "M-200", "current", timestamp, 8.0),
        ])
    readings.append(Reading("S-104", "M-100", "vibration_rms", now.isoformat(), -1.0))
    accepted, invalid = ingest_readings(readings)
    failures = load_records("failures")
    failures.append({"failure_id": "F-DEMO-01", "asset_id": "M-100", "failed_at": (now + timedelta(days=2)).isoformat(), "failure_mode": "bearing"})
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
    asset = Asset(asset_id, name, machine_class, criticality, _prompt("Installed date YYYY-MM-DD", _now().date().isoformat()))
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
    target.setdefault("sensors", []).append({"sensor_id": sensor.sensor_id, "indicator": sensor.indicator, "unit": sensor.unit})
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
    accepted, invalid = ingest_readings([Reading(sensor_id, asset["asset_id"], sensor["indicator"], _prompt("Timestamp ISO format", _now().isoformat()), value)])
    print(f"Reading stored. Valid: {accepted}; invalid: {invalid}. Invalid readings remain stored but are excluded from analysis.")


def _asset_windows(asset: dict) -> list:
    """Build a feature record every 10 minutes from the preceding 60 minutes."""
    rows = [r for r in load_records("readings") if r["asset_id"] == asset["asset_id"] and r.get("valid", True)]
    parsed = [(datetime.fromisoformat(row["ts"]), row) for row in rows]
    parsed.sort(key=lambda item: item[0])
    # Place each reading into a 10-minute window ending on the next 10-minute mark.
    window_ends = sorted({
        stamp.replace(second=0, microsecond=0, minute=(stamp.minute // 10) * 10) + timedelta(minutes=10)
        for stamp, _ in parsed
    })
    features = []
    for window_end in window_ends:
        window_start = window_end - timedelta(minutes=60)
        window_rows = [row for stamp, row in parsed if window_start < stamp <= window_end]
        if window_rows:
            features.append(calculate_window_features(asset["asset_id"], window_rows))
    return features


def analyse_assets() -> None:
    assets, alerts = load_records("assets"), load_records("alerts")
    created = 0
    for asset in assets:
        windows = _asset_windows(asset)
        if not windows:
            continue
        vibration_states, temperature_states, anomaly_states = [], [], []
        indicators_by_window = []
        threshold, expiry = threshold_for_asset(alerts, asset["asset_id"], ANOMALY_SCORE, _now())
        for feature in windows:
            conditions = threshold_conditions(feature, asset.get("class", "II"))
            indicators_by_window.append(conditions)
            vibration_states.append("vibration_rms" in conditions)
            temperature_states.append("temperature" in conditions)
            anomaly_states.append(is_anomalous(calculate_anomaly_score(feature, asset.get("class", "II")), threshold))
        for indicator, states in [("vibration_rms", vibration_states), ("temperature", temperature_states), ("anomaly_score", anomaly_states)]:
            if has_three_consecutive(states) and not any(a.get("asset_id") == asset["asset_id"] and a.get("indicator") == indicator and a.get("status") in {"new", "confirmed"} for a in alerts):
                alerts.append({"alert_id": f"AL-{uuid4().hex[:8].upper()}", "asset_id": asset["asset_id"],
                               "type": "anomaly" if indicator == "anomaly_score" else "threshold", "indicator": indicator,
                               "raised_at": windows[-1].window_end, "status": "new", "work_order_id": None,
                               "threshold_used": threshold, "threshold_expires": expiry})
                created += 1
        if count_false_alarms(alerts, asset["asset_id"], _now()) > 2:
            alerts.append({"alert_id": f"RV-{uuid4().hex[:8].upper()}", "asset_id": asset["asset_id"],
                           "type": "false_alarm_review", "indicator": "all", "raised_at": _now().isoformat(),
                           "status": "review_required", "work_order_id": None})
    save_records("alerts", alerts)
    print(f"Analysis complete. New condition alerts: {created}.")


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
    sensors = {s["sensor_id"]: [] for a in load_records("assets") for s in a.get("sensors", [])}
    for reading in readings:
        sensors.setdefault(reading["sensor_id"], []).append(reading)
    if not sensors:
        print("No registered sensors found.")
        return
    for sensor_id, sensor_readings in sensors.items():
        issues = check_sensor_health(sensor_readings, _now())
        print(f"{sensor_id}: {', '.join(issues) if issues else 'healthy'}")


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
        alert = pending[choice - 1]
    except (ValueError, IndexError):
        print("Invalid alert selection.")
        return
    asset = next((a for a in assets if a["asset_id"] == alert["asset_id"]), None)
    if not asset:
        print("Asset record not found.")
        return
    order = create_work_order(alert, asset)
    alert["status"], alert["work_order_id"] = "confirmed", order["work_order_id"]
    orders.append(order)
    save_records("alerts", alerts); save_records("work_orders", orders)
    print(f"Work order created: {order['work_order_id']} (due {order['due_by']}).")


def mark_false_alarm() -> None:
    alerts = [a for a in load_records("alerts") if a.get("status") == "new"]
    if not alerts:
        print("No new alerts to review."); return
    for i, a in enumerate(alerts, 1): print(f"{i}. {a['alert_id']} | {a['asset_id']} | {a['indicator']}")
    try: selected = alerts[int(_prompt("Select alert number")) - 1]
    except (ValueError, IndexError): print("Invalid selection."); return
    selected["status"] = "false_alarm"; selected["reviewed_by"] = _prompt("Reviewed by", "operator")
    all_alerts = load_records("alerts")
    for a in all_alerts:
        if a["alert_id"] == selected["alert_id"]: a.update(selected)
    save_records("alerts", all_alerts)
    count = count_false_alarms(all_alerts, selected["asset_id"], _now())
    print(f"Alert marked false. False alarms for this asset in the last 7 days: {count} / 2.")
    if count > 2: print("Budget exceeded: next analysis applies a +0.05 threshold adjustment for 7 days and records a review task.")


def show_work_orders() -> None:
    orders = load_records("work_orders")
    if not orders: print("No work orders found."); return
    for o in orders: print(f"{o['work_order_id']} | {o['asset_id']} | {o['description']} | Due {o['due_by']} | {o['status']}")


def update_work_order() -> None:
    orders = load_records("work_orders")
    if not orders: print("No work orders found."); return
    for i, o in enumerate(orders, 1): print(f"{i}. {o['work_order_id']} | {o['status']}")
    try: order = orders[int(_prompt("Select work order number")) - 1]
    except (ValueError, IndexError): print("Invalid selection."); return
    status = _prompt("New status (open/in_progress/completed/cancelled)").lower()
    if status not in {"open", "in_progress", "completed", "cancelled"}: print("Invalid status."); return
    order["status"] = status; order["updated_at"] = _now().isoformat()
    save_records("work_orders", orders); print(f"{order['work_order_id']} updated to {status}.")


def record_failure() -> None:
    failures = load_records("failures")
    asset_id = _prompt("Asset ID")
    if not _find_asset(asset_id): print("Asset not found."); return
    failures.append({"failure_id": f"F-{uuid4().hex[:8].upper()}", "asset_id": asset_id,
                     "failed_at": _prompt("Failure timestamp ISO format", _now().isoformat()),
                     "failure_mode": _prompt("Failure mode", "unknown")})
    save_records("failures", failures); print("Failure event recorded for model evaluation.")


def show_evaluation() -> None:
    result = evaluate_alerts(load_records("alerts"), load_records("failures"))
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
        "7": ("View threshold and anomaly alerts", show_alerts), "8": ("Check sensor health", check_health),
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
    args = parser.parse_args()
    if args.demo:
        load_demo_data(); analyse_assets(); show_alerts()
    else: run_menu()


if __name__ == "__main__":
    main()
