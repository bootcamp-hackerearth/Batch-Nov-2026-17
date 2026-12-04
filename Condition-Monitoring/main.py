
"""Menu-driven Predictive Maintenance CLI."""

from datetime import datetime
from typing import Any

from config import SETTINGS
from models.entities import (
    Asset,
    Sensor,
    Alert,
    Reading,
    FailureEvent,
)
from storage.json_store import load_data, save_data
from ingest.readings import create_reading
from features.windows import calculate_window_features
from detection.thresholds import detect_vibration_alert
from detection.health import sensor_health
from workorders.service import create_work_order
from evaluation.report import calculate_metrics, render_report
from exceptions.custom_exceptions import (
    MaintenanceError,
    DuplicateRecordError,
)


def _dt(value: str) -> datetime:
    """Convert ISO timestamp or return the current time."""
    return datetime.fromisoformat(value) if value else datetime.now()


def _next_id(
    records: list[dict[str, Any]],
    prefix: str,
    key: str
) -> str:
    """Generate the next record ID."""
    return f"{prefix}-{len(records) + 1:04d}"


def _find(
    records: list[dict[str, Any]],
    key: str,
    value: str
) -> dict[str, Any] | None:
    """Find a record using a field and its value."""
    return next(
        (item for item in records if item.get(key) == value),
        None
    )


def _convert_readings(
    records: list[dict[str, Any]]
) -> list[Reading]:
    """Convert JSON reading dictionaries into Reading objects."""
    return [
        Reading(
            sensor_id=record["sensor_id"],
            value=float(record["value"]),
            timestamp=datetime.fromisoformat(record["timestamp"]),
            valid=record.get("valid", True),
        )
        for record in records
    ]


def delete_asset(data: dict[str, Any], asset_id: str) -> None:
    """Delete an asset and all records related to it."""

    asset = _find(data["assets"], "asset_id", asset_id)

    if not asset:
        raise MaintenanceError("Asset not found.")

    # Find all sensors belonging to this asset.
    sensor_ids = {
        sensor["sensor_id"]
        for sensor in data["sensors"]
        if sensor["asset_id"] == asset_id
    }

    # Find all alerts belonging to this asset.
    alert_ids = {
        alert["alert_id"]
        for alert in data["alerts"]
        if alert["asset_id"] == asset_id
    }

    # Remove the asset.
    data["assets"] = [
        item for item in data["assets"]
        if item["asset_id"] != asset_id
    ]

    # Remove related sensors.
    data["sensors"] = [
        item for item in data["sensors"]
        if item["asset_id"] != asset_id
    ]

    # Remove readings belonging to those sensors.
    data["readings"] = [
        item for item in data["readings"]
        if item["sensor_id"] not in sensor_ids
    ]

    # Remove alerts belonging to this asset.
    data["alerts"] = [
        item for item in data["alerts"]
        if item["asset_id"] != asset_id
    ]

    # Remove failures belonging to this asset.
    data["failures"] = [
        item for item in data["failures"]
        if item["asset_id"] != asset_id
    ]

    # Remove related work orders.
    data["work_orders"] = [
        item for item in data["work_orders"]
        if item["asset_id"] != asset_id
        and item["alert_id"] not in alert_ids
    ]

    # Save the updated records into separate JSON files.
    save_data(SETTINGS.database_url, data)

    print(
        f"Asset {asset_id} and all related records "
        "deleted successfully."
    )


def run_cli() -> None:
    """Run the main CLI application."""

    data = load_data(SETTINGS.database_url)

    menu = """
========================================
   PREDICTIVE MAINTENANCE CLI
========================================

1. Add asset
2. Add sensor
3. Add sensor reading
4. Analyse readings and detect alerts
5. View feature summary
6. Check sensor health
7. Confirm alert and create work order
8. Mark alert as false alarm
9. Record equipment failure
10. Evaluation report
11. View all records
12. Delete asset and related records
0. Exit

========================================
"""

    while True:

        print(menu)
        choice = input("Choose an option: ").strip()

        try:

            # OPTION 1: ADD ASSET
            if choice == "1":

                asset_id = input("Asset ID: ").strip()

                if _find(data["assets"], "asset_id", asset_id):
                    raise DuplicateRecordError(
                        "Asset ID already exists."
                    )

                name = input("Asset name: ").strip()
                machine_class = (
                    input("Machine class (I/II): ").strip() or "II"
                ).upper()
                criticality = (
                    input("Criticality (A/B/C): ").strip() or "B"
                ).upper()

                if machine_class not in ("I", "II"):
                    raise ValueError("Machine class must be I or II.")

                if criticality not in ("A", "B", "C"):
                    raise ValueError("Criticality must be A, B or C.")

                asset = Asset(
                    asset_id,
                    name,
                    machine_class,
                    criticality
                )

                data["assets"].append({
                    "asset_id": asset.asset_id,
                    "name": asset.name,
                    "machine_class": asset.machine_class,
                    "criticality": asset.criticality,
                })

                save_data(SETTINGS.database_url, data)

                print(f"Asset {asset_id} added successfully.")

            # OPTION 2: ADD SENSOR
            elif choice == "2":

                asset_id = input("Asset ID: ").strip()

                if not _find(data["assets"], "asset_id", asset_id):
                    raise MaintenanceError("Asset not found.")

                sensor_id = input("Sensor ID: ").strip()

                if _find(data["sensors"], "sensor_id", sensor_id):
                    raise DuplicateRecordError(
                        "Sensor ID already exists."
                    )

                indicator = input(
                    "Indicator (vibration_rms / bearing_temperature / motor_current): "
                ).strip().lower()

                allowed_indicators = (
                    "vibration_rms",
                    "bearing_temperature",
                    "motor_current",
                )

                if indicator not in allowed_indicators:
                    raise ValueError("Invalid sensor indicator.")

                sensor = Sensor(
                    sensor_id,
                    asset_id,
                    indicator
                )

                data["sensors"].append({
                    "sensor_id": sensor.sensor_id,
                    "asset_id": sensor.asset_id,
                    "indicator": sensor.indicator,
                })

                save_data(SETTINGS.database_url, data)

                print(f"Sensor {sensor_id} added successfully.")

            # OPTION 3: ADD SENSOR READING
            elif choice == "3":

                sensor_id = input("Sensor ID: ").strip()

                sensor = _find(
                    data["sensors"],
                    "sensor_id",
                    sensor_id
                )

                if not sensor:
                    raise MaintenanceError("Sensor not found.")

                value = float(input("Reading value: "))

                timestamp_input = input(
                    "Timestamp ISO (Enter for now): "
                ).strip()

                timestamp = _dt(timestamp_input)

                reading = create_reading(
                    sensor_id,
                    sensor["indicator"],
                    value,
                    timestamp
                )

                data["readings"].append({
                    "sensor_id": reading.sensor_id,
                    "value": reading.value,
                    "timestamp": reading.timestamp.isoformat(),
                    "valid": reading.valid,
                })

                save_data(SETTINGS.database_url, data)

                print("Reading saved successfully.")

            # OPTION 4: ANALYSE READINGS
            elif choice == "4":

                created = 0

                all_readings = _convert_readings(data["readings"])

                for sensor in data["sensors"]:

                    if sensor["indicator"] != "vibration_rms":
                        continue

                    asset_record = _find(
                        data["assets"],
                        "asset_id",
                        sensor["asset_id"]
                    )

                    if not asset_record:
                        continue

                    asset = Asset(
                        asset_record["asset_id"],
                        asset_record["name"],
                        asset_record.get("machine_class", "II"),
                        asset_record.get("criticality", "B"),
                    )

                    alert = detect_vibration_alert(
                        asset,
                        sensor["sensor_id"],
                        all_readings,
                        _next_id(data["alerts"], "ALT", "alert_id"),
                    )

                    if alert is None:
                        continue

                    existing_active_alert = any(
                        record["asset_id"] == alert.asset_id
                        and record["indicator"] == alert.indicator
                        and record["status"] in ("new", "confirmed")
                        for record in data["alerts"]
                    )

                    if existing_active_alert:
                        continue

                    data["alerts"].append({
                        "alert_id": alert.alert_id,
                        "asset_id": alert.asset_id,
                        "indicator": alert.indicator,
                        "message": alert.message,
                        "status": alert.status,
                        "created_at": alert.created_at.isoformat(),
                        "false_alarm_reason": None,
                    })

                    created += 1

                save_data(SETTINGS.database_url, data)

                print(
                    f"Analysis complete. New alerts: {created}"
                )

            # OPTION 5: VIEW FEATURE SUMMARY
            elif choice == "5":

                for asset in data["assets"]:

                    asset_sensors = [
                        sensor
                        for sensor in data["sensors"]
                        if sensor["asset_id"] == asset["asset_id"]
                    ]

                    for sensor in asset_sensors:

                        sensor_readings = [
                            reading
                            for reading in _convert_readings(
                                data["readings"]
                            )
                            if reading.sensor_id == sensor["sensor_id"]
                        ]

                        feature = calculate_window_features(
                            asset["asset_id"],
                            sensor["indicator"],
                            sensor_readings,
                        )

                        print(
                            f"{asset['asset_id']} | "
                            f"{sensor['indicator']} | "
                            f"mean={feature.mean} "
                            f"peak={feature.peak} "
                            f"count={feature.count}"
                        )

            # OPTION 6: CHECK SENSOR HEALTH
            elif choice == "6":

                all_readings = _convert_readings(data["readings"])

                for sensor in data["sensors"]:

                    sensor_readings = [
                        reading
                        for reading in all_readings
                        if reading.sensor_id == sensor["sensor_id"]
                    ]

                    health = sensor_health(sensor_readings)

                    print(
                        f"{sensor['sensor_id']} | "
                        f"{sensor['asset_id']} | {health}"
                    )

            # OPTION 7: CONFIRM ALERT AND CREATE WORK ORDER
            elif choice == "7":

                alert_id = input("Alert ID: ").strip()

                record = _find(
                    data["alerts"],
                    "alert_id",
                    alert_id
                )

                if not record:
                    raise MaintenanceError("Alert not found.")

                asset = _find(
                    data["assets"],
                    "asset_id",
                    record["asset_id"]
                )

                if not asset:
                    raise MaintenanceError("Related asset not found.")

                alert = Alert(
                    alert_id=record["alert_id"],
                    asset_id=record["asset_id"],
                    indicator=record["indicator"],
                    message=record["message"],
                    status=record["status"],
                    created_at=datetime.fromisoformat(
                        record["created_at"]
                    ),
                )

                technician_note = input(
                    "Technician note: "
                ).strip()

                work_order = create_work_order(
                    alert,
                    asset.get("criticality", "B"),
                    _next_id(
                        data["work_orders"],
                        "WO",
                        "work_order_id"
                    ),
                    technician_note,
                )

                record["status"] = "confirmed"

                data["work_orders"].append({
                    "work_order_id": work_order.work_order_id,
                    "alert_id": work_order.alert_id,
                    "asset_id": work_order.asset_id,
                    "priority": work_order.priority,
                    "due_at": work_order.due_at.isoformat(),
                    "status": work_order.status,
                    "technician_note": work_order.technician_note,
                })

                save_data(SETTINGS.database_url, data)

                print(
                    f"Work order created: {work_order.work_order_id}"
                )
                print(
                    f"Priority {work_order.priority} | "
                    f"Due by {work_order.due_at.isoformat()}"
                )

            # OPTION 8: MARK FALSE ALARM
            elif choice == "8":

                alert_id = input("Alert ID: ").strip()

                record = _find(
                    data["alerts"],
                    "alert_id",
                    alert_id
                )

                if not record:
                    raise MaintenanceError("Alert not found.")

                if record["status"] != "new":
                    raise MaintenanceError(
                        "Only new alerts can be marked as false alarms."
                    )

                reason = input("Reason: ").strip()

                record["status"] = "false_alarm"
                record["false_alarm_reason"] = reason

                save_data(SETTINGS.database_url, data)

                print("Alert marked as false alarm.")

            # OPTION 9: RECORD EQUIPMENT FAILURE
            elif choice == "9":

                asset_id = input("Asset ID: ").strip()

                if not _find(data["assets"], "asset_id", asset_id):
                    raise MaintenanceError("Asset not found.")

                failure_id = _next_id(
                    data["failures"],
                    "FAIL",
                    "failure_id"
                )

                timestamp_input = input(
                    "Failure time ISO (Enter for now): "
                ).strip()

                description = input(
                    "Failure description: "
                ).strip()

                failure = FailureEvent(
                    failure_id,
                    asset_id,
                    _dt(timestamp_input),
                    description,
                )

                data["failures"].append({
                    "failure_id": failure.failure_id,
                    "asset_id": failure.asset_id,
                    "occurred_at": failure.occurred_at.isoformat(),
                    "description": failure.description,
                })

                save_data(SETTINGS.database_url, data)

                print(
                    f"Failure recorded: {failure.failure_id}"
                )

            # OPTION 10: EVALUATION REPORT
            elif choice == "10":

                alerts = [
                    Alert(
                        alert_id=record["alert_id"],
                        asset_id=record["asset_id"],
                        indicator=record["indicator"],
                        message=record["message"],
                        status=record["status"],
                        created_at=datetime.fromisoformat(
                            record["created_at"]
                        ),
                    )
                    for record in data["alerts"]
                ]

                failures = [
                    FailureEvent(
                        record["failure_id"],
                        record["asset_id"],
                        datetime.fromisoformat(
                            record["occurred_at"]
                        ),
                        record["description"],
                    )
                    for record in data["failures"]
                ]

                metrics = calculate_metrics(
                    alerts,
                    failures
                )

                print(render_report(metrics))

            # OPTION 11: VIEW ALL RECORDS
            elif choice == "11":

                for table, records in data.items():

                    print(
                        f"\n{table.upper()} ({len(records)})"
                    )

                    for record in records:
                        print(record)

            # OPTION 12: DELETE ASSET AND RELATED RECORDS
            elif choice == "12":

                asset_id = input(
                    "Enter Asset ID to delete: "
                ).strip()

                asset = _find(
                    data["assets"],
                    "asset_id",
                    asset_id
                )

                if not asset:
                    raise MaintenanceError("Asset not found.")

                print(
                    f"\nAsset found: {asset['asset_id']} - "
                    f"{asset['name']}"
                )

                confirmation = input(
                    "This will permanently delete the asset, "
                    "its sensors, readings, alerts, failures "
                    "and work orders. Continue? (yes/no): "
                ).strip().lower()

                if confirmation == "yes":

                    delete_asset(data, asset_id)

                else:

                    print("Asset deletion cancelled.")

            # OPTION 0: EXIT
            elif choice == "0":

                print("Goodbye.")
                break

            else:

                print("Please choose a valid menu option.")

        except (ValueError, MaintenanceError) as exc:

            print(f"Error: {exc}")

        except Exception as exc:

            print(f"Unexpected error: {exc}")


if __name__ == "__main__":
    run_cli()
