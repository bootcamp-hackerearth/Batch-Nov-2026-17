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


"""Generate dynamic demo data for Predictive Maintenance & Condition Monitoring."""

from datetime import datetime, timedelta

DEMO_SENSOR_IDS = {
    "S-101", "S-102", "S-103", "S-104",
    "S-201", "S-202", "S-203","S-204"
}



def load_demo_data() -> None:
    """Load demo assets and sensor readings."""

    now = datetime.now().replace(microsecond=0)

    # --------------------------------------------------
    # 1. Create demo assets
    # --------------------------------------------------

    demo_assets = [
        {
            "asset_id": "M-100",
            "name": "Main Motor",
            "class": "II",
            "criticality": "A",
            "installed_on": "2024-01-10",
            "sensors": [
                {"sensor_id": "S-101", "indicator": "vibration_rms", "unit": "mm/s"},
                {"sensor_id": "S-102", "indicator": "temperature", "unit": "°C"},
                {"sensor_id": "S-103", "indicator": "current", "unit": "A"},
                {"sensor_id": "S-104", "indicator": "vibration_rms", "unit": "mm/s"},
                {"sensor_id": "S-204", "indicator": "current", "unit": "A"}
            ]
        },
        {
            "asset_id": "M-200",
            "name": "Production Motor",
            "class": "I",
            "criticality": "B",
            "installed_on": "2024-03-15",
            "sensors": [
                {"sensor_id": "S-201", "indicator": "vibration_rms", "unit": "mm/s"},
                {"sensor_id": "S-202", "indicator": "temperature", "unit": "°C"},
                {"sensor_id": "S-203", "indicator": "current", "unit": "A"}
            ]
        }
    ]

    # Preserve other assets and replace demo assets.
    assets = load_records("assets")
    demo_asset_ids = {"M-100", "M-200"}

    assets = [
        asset for asset in assets
        if asset.get("asset_id") not in demo_asset_ids
    ]

    assets.extend(demo_assets)
    save_records("assets", assets)

    
    assets.extend(demo_assets)
    save_records("assets", assets)

    # --------------------------------------------------
    # Reset previous alerts for demo assets
    # --------------------------------------------------

    existing_alerts = load_records("alerts")

    existing_alerts = [
        alert for alert in existing_alerts
        if alert.get("asset_id") not in demo_asset_ids
    ]

    save_records("alerts", existing_alerts)
  # --------------------------------------------------
    # 2. Remove previous readings for demo sensors
    # --------------------------------------------------

    existing_readings = load_records("readings")

    existing_readings = [
        reading for reading in existing_readings
        if reading.get("sensor_id") not in DEMO_SENSOR_IDS
    ]

    save_records("readings", existing_readings)


    save_records("readings", existing_readings)

    # --------------------------------------------------
    # 3. Generate dynamic sensor readings
    # --------------------------------------------------

    readings = []

    def add_reading(
        sensor_id: str,
        asset_id: str,
        indicator: str,
        minutes_ago: int,
        value: float
    ) -> None:
        """Create a reading using a timestamp relative to now."""

        timestamp = (now - timedelta(minutes=minutes_ago)).isoformat()

        readings.append(
            Reading(
                sensor_id=sensor_id,
                asset_id=asset_id,
                indicator=indicator,
                ts=timestamp,
                value=value
            )
        )

    # --------------------------------------------------
    # M-100: CLASS II - HIGH VIBRATION
    # Threshold = 7.1 mm/s
    # --------------------------------------------------

    class_ii_vibration = [
        8.0, 8.2, 8.5, 8.7, 8.4,
        8.8, 9.0, 8.6, 8.9
    ]

    for minutes_ago, value in zip(
        range(80, -1, -10),
        class_ii_vibration
    ):
        add_reading(
            "S-101", "M-100", "vibration_rms",
            minutes_ago, value
        )

    # --------------------------------------------------
    # M-100: CLASS II - HIGH TEMPERATURE
    # Threshold = 85°C
    # --------------------------------------------------

    class_ii_temperature = [
        87.0, 88.0, 89.0, 90.0, 91.0,
        92.0, 93.0, 94.0, 95.0
    ]

    for minutes_ago, value in zip(
        range(80, -1, -10),
        class_ii_temperature
    ):
        add_reading(
            "S-102", "M-100", "temperature",
            minutes_ago, value
        )

    # --------------------------------------------------
    # M-100: S-103 - SILENT SENSOR
    # --------------------------------------------------

    add_reading("S-103", "M-100", "current", 120, 12.0)

    # --------------------------------------------------
    # M-100: S-104 - INVALID READING
    # --------------------------------------------------

    add_reading("S-104", "M-100", "vibration_rms", 0, -1.0)
    # --------------------------------------------------
    # M-100: S-204 - STUCK SENSOR
    # Same value repeated for more than 60 minutes
    # --------------------------------------------------

    stuck_value = 15.0

    for minutes_ago in range(80, -1, -10):
        add_reading(
            "S-204",
            "M-100",
            "current",
            minutes_ago,
            stuck_value
        )
    # --------------------------------------------------
    # M-200: CLASS I - HIGH VIBRATION
    # Threshold = 4.5 mm/s
    # --------------------------------------------------

    class_i_vibration = [
        5.0, 5.2, 5.5, 5.7, 5.4,
        5.8, 6.0, 5.6, 5.9
    ]

    for minutes_ago, value in zip(
        range(80, -1, -10),
        class_i_vibration
    ):
        add_reading(
            "S-201", "M-200", "vibration_rms",
            minutes_ago, value
        )

    # --------------------------------------------------
    # M-200: CLASS I - HIGH TEMPERATURE
    # Threshold = 85°C
    # --------------------------------------------------

    class_i_temperature = [
        86.0, 87.0, 88.0, 89.0, 90.0,
        91.0, 92.0, 93.0, 94.0
    ]

    for minutes_ago, value in zip(
        range(80, -1, -10),
        class_i_temperature
    ):
        add_reading(
            "S-202", "M-200", "temperature",
            minutes_ago, value
        )

    # --------------------------------------------------
    # M-200: S-203 - HEALTHY CURRENT SENSOR
    # --------------------------------------------------

    add_reading("S-203", "M-200", "current", 20, 8.0)
    add_reading("S-203", "M-200", "current", 10, 8.2)
    add_reading("S-203", "M-200", "current", 0, 8.1)

    # --------------------------------------------------
    # 4. Save readings through ingestion module
    # --------------------------------------------------
    # 4. Save readings through the ingestion module

    accepted, invalid = ingest_readings(readings)

    print(
        f"Demo data loaded. Readings accepted: {accepted}; "
        f"invalid readings: {invalid}."
    )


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
    """Analyse asset readings and generate condition alerts."""

    assets = load_records("assets")
    alerts = load_records("alerts")

    created = 0

    for asset in assets:

        windows = _asset_windows(asset)

        if not windows:
            continue

        vibration_states = []
        temperature_states = []
        anomaly_states = []

        threshold, expiry = threshold_for_asset(
            alerts,
            asset["asset_id"],
            ANOMALY_SCORE,
            _now()
        )

        # Check every feature window
        for feature in windows:

            conditions = threshold_conditions(
                feature,
                asset.get("class", "II")
            )

            vibration_states.append(
                "vibration_rms" in conditions
            )

            temperature_states.append(
                "temperature" in conditions
            )

            score = calculate_anomaly_score(
                feature,
                asset.get("class", "II")
            )

            anomaly_states.append(
                is_anomalous(score, threshold)
            )

        # Check three consecutive windows
        alert_checks = [
            ("vibration_rms", vibration_states, "threshold"),
            ("temperature", temperature_states, "threshold"),
            ("anomaly_score", anomaly_states, "anomaly")
        ]

        for indicator, states, alert_type in alert_checks:

            if not has_three_consecutive(states):
                continue

            # Prevent duplicate active alerts
            already_exists = any(
                alert.get("asset_id") == asset["asset_id"]
                and alert.get("indicator") == indicator
                and alert.get("type") == alert_type
                and alert.get("status") in {"new", "confirmed"}
                for alert in alerts
            )

            if already_exists:
                continue

            new_alert = {
                "alert_id": f"AL-{uuid4().hex[:8].upper()}",
                "asset_id": asset["asset_id"],
                "type": alert_type,
                "indicator": indicator,
                "raised_at": windows[-1].window_end,
                "status": "new",
                "work_order_id": None,
                "threshold_used": threshold,
                "threshold_expires": expiry
            }

            alerts.append(new_alert)
            created += 1

        # Check false alarm budget
        if count_false_alarms(
            alerts,
            asset["asset_id"],
            _now()
        ) > 2:

            alerts.append({
                "alert_id": f"RV-{uuid4().hex[:8].upper()}",
                "asset_id": asset["asset_id"],
                "type": "false_alarm_review",
                "indicator": "all",
                "raised_at": _now().isoformat(),
                "status": "review_required",
                "work_order_id": None
            })

    # Save all alerts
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
    """Check all registered sensor health and save current health records."""

    # 1. Load existing application data
    readings = load_records("readings")
    assets = load_records("assets")
    alerts = load_records("alerts")

    sensors = {}

    # 2. Register all sensors from registered assets
    for asset in assets:
        for sensor in asset.get("sensors", []):
            sensors[str(sensor["sensor_id"])] = {
                "asset_id": asset["asset_id"],
                "indicator": sensor["indicator"],
                "readings": []
            }

    if not sensors:
        print("No registered sensors found.")
        return

    # 3. Group readings according to sensor ID
    for reading in readings:
        sensor_id = str(reading.get("sensor_id"))

        if sensor_id in sensors:
            sensors[sensor_id]["readings"].append(reading)

    # 4. Prepare health records
    health_records = []
    created = 0
    checked_at = _now()

    # 5. Check every registered sensor
    for sensor_id, sensor in sensors.items():

        issues = check_sensor_health(
            sensor["readings"],
            checked_at
        )

        # 6. Determine current health status
        if "sensor_stuck" in issues:
            status = "sensor_stuck"
        elif "sensor_silent" in issues:
            status = "sensor_silent"
        else:
            status = "healthy"

        print(f"{sensor_id}: {status}")

        # Store current health status
        health_records.append({
            "sensor_id": sensor_id,
            "asset_id": sensor["asset_id"],
            "indicator": sensor["indicator"],
            "health_status": status,
            "checked_at": checked_at.isoformat()
        })

        # 7. Create alerts for unhealthy sensors
        for issue in issues:

            # Check whether an active alert already exists
            duplicate = any(
                str(alert.get("sensor_id")) == sensor_id
                and alert.get("type") == issue
                and alert.get("status") in ("new", "confirmed")
                for alert in alerts
            )

            if duplicate:
                continue

            # Create a new sensor health alert
            alerts.append({
                "alert_id": f"AL-{uuid4().hex[:8].upper()}",
                "asset_id": sensor["asset_id"],
                "sensor_id": sensor_id,
                "type": issue,
                "indicator": sensor["indicator"],
                "raised_at": checked_at.isoformat(),
                "status": "new",
                "work_order_id": None
            })

            created += 1

    # 8. Save sensor health records and alerts
    health_file = DATA_FILES["sensor_health"]

    print("\nSaving sensor health records...")
    print("Target file:", health_file)

    save_records("sensor_health", health_records)
    save_records("alerts", alerts)

    print("\nSensor health records updated:", len(health_records))
    print("New sensor health alerts created:", created)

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

    orders = load_records("work_orders")

    if not orders:
        print("No work orders found.")
        return

    work_order_id = _prompt("Work Order ID").strip()

    # Find the work order using its ID
    order = next(
        (
            o for o in orders
            if o["work_order_id"].lower() == work_order_id.lower()
        ),
        None
    )

    if not order:
        print("Work Order not found.")
        return

    # Check whether the work order is already completed
    if order.get("status", "").upper() == "COMPLETED":
        print(
            "ALERT: This work order is already completed "
            "and cannot be marked as a failure."
        )
        return

    # Record failure only if the work order is not completed
    failures = load_records("failures")

    failures.append({
        "failure_id": f"F-{uuid4().hex[:8].upper()}",
        "asset_id": order["asset_id"],
        "failed_at": _prompt(
            "Failure timestamp ISO format",
            _now().isoformat()
        ),
        "failure_mode": _prompt("Failure mode", "unknown")
    })

    save_records("failures", failures)

    print("Failure event recorded for model evaluation.")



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
