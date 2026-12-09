"""Menu-driven CLI for the Sprint 1 demonstration."""
from datetime import datetime, timezone
from .models import Asset, Sensor
from .storage import load_records
from .service import (
    add_asset, add_sensor, add_readings, analyse_asset, sensor_health,
    confirm_alert, mark_false_alarm, record_failure, train_model_for_asset,
    evaluate_saved_model,
)


def _prompt(label: str) -> str:
    return input(label).strip()


def run() -> None:
    menu = """
MFG-CP-05 | Predictive Maintenance & Condition Monitoring
1. Add asset
2. Add sensor
3. Add sensor reading
4. Analyse asset readings
5. View feature windows
6. Check sensor health and create health alerts
7. Confirm alert and create work order
8. Mark alert as false alarm
9. View alerts
10. View work orders
11. View all records
12. Record equipment failure
13. Train an asset Isolation Forest (requires 14 days of healthy windows)
14. Evaluate alerts against labelled failures
0. Exit
"""
    while True:
        print(menu)
        choice = _prompt("Choose an option: ")
        try:
            if choice == "1":
                asset = Asset(
                    _prompt("Asset ID: "), _prompt("Asset name: "),
                    _prompt("Machine class (I/II): ").upper(),
                    _prompt("Criticality (A/B/C): ").upper(),
                    _prompt("Installed on (YYYY-MM-DD): "),
                )
                add_asset(asset)
                print("Asset saved.")
            elif choice == "2":
                sensor = Sensor(
                    _prompt("Sensor ID: "), _prompt("Asset ID: "),
                    _prompt("Indicator (vibration_rms/temperature/current): "),
                    _prompt("Unit: "),
                )
                add_sensor(sensor)
                print("Sensor saved.")
            elif choice == "3":
                sensor_id = _prompt("Sensor ID: ")
                sensor = next(
                    (row for row in load_records("sensors")
                     if row["sensor_id"] == sensor_id), None
                )
                if sensor is None:
                    raise ValueError("Sensor not found")
                value = float(_prompt("Reading value: "))
                reading = {
                    "sensor_id": sensor_id, "asset_id": sensor["asset_id"],
                    "indicator": sensor["indicator"], "value": value,
                    "ts": datetime.now(timezone.utc).isoformat(),
                }
                print("Accepted / invalid:", add_readings([reading]))
            elif choice == "4":
                feature, alerts = analyse_asset(_prompt("Asset ID: "))
                print("Feature window:", feature)
                print("Alerts:", [row for row in alerts if row["status"] == "new"])
            elif choice == "5":
                print(*load_records("windows"), sep="\\n")
            elif choice == "6":
                print("Sensor health issues:", sensor_health())
                print("Saved alerts:", *load_records("alerts"), sep="\\n")
            elif choice == "7":
                print(confirm_alert(
                    _prompt("Alert ID: "), _prompt("Technician note: ")
                ))
            elif choice == "8":
                print(mark_false_alarm(
                    _prompt("Alert ID: "), _prompt("Reviewed by: ")
                ))
            elif choice == "9":
                print(*load_records("alerts"), sep="\\n")
            elif choice == "10":
                print(*load_records("work_orders"), sep="\\n")
            elif choice == "11":
                for collection in (
                    "assets", "sensors", "readings", "windows", "alerts",
                    "failures", "model_versions", "work_orders",
                ):
                    print(f"\\n{collection.upper()}")
                    print(*load_records(collection), sep="\\n")
            elif choice == "12":
                print(record_failure(
                    _prompt("Asset ID: "),
                    _prompt("Failure timestamp (ISO 8601): "),
                    _prompt("Failure mode: "),
                ))
            elif choice == "13":
                print(train_model_for_asset(_prompt("Asset ID: ")))
            elif choice == "14":
                start = datetime.fromisoformat(_prompt("Test start (ISO 8601): "))
                end = datetime.fromisoformat(_prompt("Test end (ISO 8601): "))
                print(evaluate_saved_model(start, end))
            elif choice == "0":
                print("Exiting MFG-CP-05. Goodbye.")
                break
            else:
                print("Please choose a valid menu option.")
        except (ValueError, KeyError) as exc:
            print(f"Input or business-rule error: {exc}")
        except Exception as exc:
            print(f"Unexpected application error: {exc}")


if __name__ == "__main__":
    run()
