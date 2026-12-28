import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict
from app.extensions import db, utcnow

from app import create_app
from app.extensions import db
from app.models import Asset, Alert, SensorReading, Sensor
from app.rules import run_rules
from app.health import sensor_health
from app.report import detection_summary
from app.alerts import confirm_alert, false_alarm
from app.cli.csv_store import export_readings, import_readings, DEFAULT_CSV
from app.config import current_rule_settings
from app.cli.validators import validate_indicator, parse_cli_datetime, validate_time_range
from app.cli.exceptions import InputValidationError

HISTORY = Path("data/cli_history.json")


def save_history(event: Dict[str, Any]) -> None:
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []
    except (OSError, json.JSONDecodeError):
        data = []
    data.append({"at": utcnow().isoformat(), "event": event})
    with HISTORY.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)


def show_readings() -> None:
    asset_id = input("Asset ID: ").strip()
    indicator = input("Indicator (vibration_rms/temperature/current): ").strip()
    try:
        indicator = validate_indicator(indicator)
    except InputValidationError as exc:
        print(exc)
        return
    start = input("Start (YYYY-MM-DD HH:MM:SS): ").strip()
    end = input("End (YYYY-MM-DD HH:MM:SS): ").strip()
    try:
        start_dt, end_dt = parse_cli_datetime(start), parse_cli_datetime(end)
        validate_time_range(start_dt, end_dt)
    except InputValidationError as exc:
        print(exc)
        return
    if not Asset.query.get(asset_id):
        print("Unknown asset ID.")
        return
    rows = (SensorReading.query.join(Sensor, Sensor.sensor_id == SensorReading.sensor_id)
        .filter(Sensor.asset_id == asset_id, Sensor.indicator == indicator,
                SensorReading.reading_time >= start_dt,
                SensorReading.reading_time <= end_dt)
        .order_by(SensorReading.reading_time).all())
    lo, hi = {"vibration_rms": (0, 100), "temperature": (-20, 150),
              "current": (0, 500)}[indicator]
    valid_readings = [
        {"sensor_id": row.sensor_id, "reading_time": row.reading_time.isoformat(sep=" "),
         "value": float(row.value)}
        for row in rows if row.value is not None and lo <= float(row.value) <= hi
    ]
    print(f"Valid readings: {len(valid_readings)} | Invalid excluded: {len(rows)-len(valid_readings)}")
    for item in valid_readings[:100]:
        print(item)
    save_history({"action": "readings_query", "asset_id": asset_id,
                  "indicator": indicator, "valid": len(valid_readings),
                  "invalid": len(rows)-len(valid_readings)})


def menu() -> None:
    app = create_app()
    with app.app_context():
        while True:
            print("\nMFG-CP-05 | Sprint 1 CLI + Sprint 2 API")
            print("Rule configuration:", current_rule_settings())
            print("1. List assets")
            print("2. Read readings (F-01)")
            print("3. Run threshold and trend rules (F-02/F-03)")
            print("4. List alerts")
            print("5. Confirm alert / create work order (F-04/F-05)")
            print("6. Mark false alarm (F-04)")
            print("7. Sensor and asset health (F-06)")
            print("8. Detection summary (F-07)")
            print("9. Export readings to CSV")
            print("10. Import readings from CSV")
            print("11. Show CLI history")
            print("0. Exit")
            choice = input("Choose: ").strip()
            try:
                if choice == "1":
                    for asset in Asset.query.order_by(Asset.asset_id):
                        print(asset.asset_id, asset.name, asset.asset_class,
                              asset.criticality, asset.zone)
                elif choice == "2":
                    show_readings()
                elif choice == "3":
                    result = run_rules()
                    print(result)
                    save_history({"action": "run_rules", **result})
                elif choice == "4":
                    status = input("Status (open/confirmed/false_alarm/all) [open]: ").strip() or "open"
                    query = Alert.query if status == "all" else Alert.query.filter_by(status=status)
                    for alert in query.order_by(Alert.raised_at.desc()).all():
                        print(alert.alert_id, alert.asset_id, alert.indicator,
                              alert.alert_type, alert.status, alert.raised_at)
                elif choice == "5":
                    try:
                        alert_id = int(input("Alert ID: "))
                        order, error = confirm_alert(alert_id)
                        print(error or f"Work order {order.work_order_id}; due {order.due_by}")
                    except (ValueError, LookupError):
                        print("Invalid alert ID.")
                elif choice == "6":
                    try:
                        alert_id = int(input("Alert ID: "))
                        reason = input("Reason: ")
                        print("Updated" if false_alarm(alert_id, reason)
                              else "Alert is not open or reason missing")
                    except ValueError:
                        print("Invalid alert ID.")
                elif choice == "7":
                    print(json.dumps(sensor_health(datetime.fromisoformat(
                        app.config["AS_OF_TIME"])), indent=2))
                elif choice == "8":
                    print(json.dumps(detection_summary(), indent=2))
                elif choice == "9":
                    count = export_readings(DEFAULT_CSV)
                    print(f"Exported {count} readings to {DEFAULT_CSV}")
                elif choice == "10":
                    result = import_readings(DEFAULT_CSV)
                    print(result)
                elif choice == "11":
                    try:
                        print(HISTORY.read_text(encoding="utf-8") if HISTORY.exists()
                              else "No CLI history yet.")
                    except OSError as exc:
                        print(f"Could not read history: {exc}")
                elif choice == "0":
                    print("Exiting MFG-CP-05.")
                    break
                else:
                    print("Choose a valid menu option.")
            except Exception as exc:
                db.session.rollback()
                print(f"Operation failed safely: {exc}")


if __name__ == "__main__":
    menu()
