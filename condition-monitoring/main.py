from datetime import datetime
from pathlib import Path
from math import isfinite

from config import (
    VIB_LIMIT_CLASS_I,
    VIB_LIMIT_CLASS_II,
    TEMP_LIMIT_C,
    ANOMALY_SCORE,
    SILENT_MINUTES,
    STUCK_MINUTES,
    FALSE_ALARM_BUDGET_WEEK
)

from models.entities import (
    Asset, Sensor, Reading, display_readings
)

from models.records import (
    add_asset, search_asset, update_asset,
    delete_asset, demonstrate_records
)

from models.evaluate import (
    demonstrate_evaluation,
    demonstrate_generators,
    demonstrate_promotion
)

from features.windows import (
    demonstrate_collections,
    calculate_valid_window_features
)

from decorators import demonstrate_decorators

from ingest.readings import demonstrate_ingestion
from ingest.validity import is_valid_reading
from ingest.api_client import demonstrate_api

from detection.thresholds import demonstrate_oop
from detection.anomaly import (
    demonstrate_anomaly,
    demonstrate_budget
)

from workorders.create import demonstrate_workorders

from storage import (
    save_records,
    load_records,
    MaintenanceStorageError
)


DATA_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "maintenance_records.json"
)


def asset_information():
    print("\nASSET INFORMATION AND CONFIGURATION")

    asset_id = input("Enter asset ID: ").strip().upper()
    asset_name = input("Enter asset name: ").strip().title()
    machine_class = input("Machine class (I/II): ").strip().upper()
    criticality = input("Criticality (A/B/C): ").strip().upper()
    installed_on = input("Installation date (YYYY-MM-DD): ").strip()

    if not asset_id or not asset_name:
        raise ValueError("Asset ID and name are required")

    if machine_class not in ("I", "II"):
        raise ValueError("Machine class must be I or II")

    if criticality not in ("A", "B", "C"):
        raise ValueError("Criticality must be A, B or C")

    datetime.strptime(installed_on, "%Y-%m-%d")

    asset = Asset(
        asset_id, asset_name, machine_class,
        criticality, installed_on
    )

    for key, value in vars(asset).items():
        print(f"{key}: {value}")

    vibration_limit = (
        VIB_LIMIT_CLASS_I
        if machine_class == "I"
        else VIB_LIMIT_CLASS_II
    )

    print("\nCONFIGURED MAINTENANCE LIMITS")
    print(f"Vibration limit: {vibration_limit} mm/s")
    print(f"Temperature limit: {TEMP_LIMIT_C} C")
    print(f"Anomaly threshold: {ANOMALY_SCORE}")
    print(f"Silent sensor: {SILENT_MINUTES} minutes")
    print(f"Stuck sensor: {STUCK_MINUTES} minutes")
    print(f"Weekly false alarm budget: {FALSE_ALARM_BUDGET_WEEK}")


def sensor_information():
    print("\nSENSOR INFORMATION")

    sensor_id = input("Enter sensor ID: ")
    asset_id = input("Enter asset ID: ")
    indicator = input(
        "Indicator (vibration_rms/temperature/current): "
    ).strip().lower()

    units = {
        "vibration_rms": "mm/s",
        "temperature": "C",
        "current": "A"
    }

    if indicator not in units:
        raise ValueError("Unsupported sensor indicator")

    if not sensor_id.strip() or not asset_id.strip():
        raise ValueError("Sensor ID and asset ID are required")

    sensor = Sensor(
        sensor_id, asset_id, indicator, units[indicator]
    )

    for key, value in vars(sensor).items():
        print(f"{key}: {value}")

    value = float(input("Enter sensor reading: "))

    if not isfinite(value):
        raise ValueError("Reading must be a finite number")

    valid = is_valid_reading(sensor.indicator, value)

    print(f"Reading: {value} {sensor.unit}")
    print(f"Valid: {valid}")


def maintenance_calculations():
    print("\nMAINTENANCE CALCULATIONS")

    asset_id = input("Enter asset ID: ").strip().upper()

    if not asset_id:
        raise ValueError("Asset ID is required")

    raw_values = input(
        "Enter vibration readings separated by commas: "
    )

    values = [
        float(value.strip())
        for value in raw_values.split(",")
    ]

    if not all(isfinite(value) for value in values):
        raise ValueError("Readings must be finite numbers")

    timestamp = datetime.now().astimezone().isoformat()

    readings = [
        Reading(
            f"{asset_id}-VIB",
            timestamp,
            value,
            is_valid_reading("vibration_rms", value)
        )
        for value in values
    ]

    feature = calculate_valid_window_features(
        asset_id,
        timestamp,
        readings,
        [],
        []
    )

    print("Valid readings:", [
        reading.value for reading in readings
        if reading.valid
    ])

    print("Invalid readings:", [
        reading.value for reading in readings
        if not reading.valid
    ])

    print("Mean vibration RMS:", feature.vibration_rms)
    print("Peak vibration:", feature.vibration_peak)
    print("Kurtosis:", feature.vibration_kurtosis)


def inventory_menu(inventory):
    while True:
        print("\nASSET INVENTORY MANAGEMENT")
        print("1. Add asset")
        print("2. Search asset")
        print("3. Update asset")
        print("4. Delete asset")
        print("5. Display inventory")
        print("6. Data structure demonstration")
        print("0. Back")

        choice = input("Enter choice: ").strip()

        if choice == "0":
            return

        if choice == "5":
            if not inventory:
                print("Inventory is empty.")

            for asset_id, name in inventory.items():
                print(f"{asset_id}: {name}")

        elif choice == "6":
            demonstrate_records()

        elif choice in ("1", "2", "3", "4"):
            asset_id = input(
                "Enter asset ID: "
            ).strip().upper()

            if not asset_id:
                print("Asset ID is required.")
                continue

            if choice in ("1", "3"):
                name = input(
                    "Enter asset name: "
                ).strip().title()

                if not name:
                    print("Asset name is required.")
                    continue

                if choice == "1":
                    success = add_asset(
                        inventory, asset_id, name
                    )
                    print(
                        "Asset added."
                        if success else "Asset already exists."
                    )

                else:
                    success = update_asset(
                        inventory, asset_id, name
                    )
                    print(
                        "Asset updated."
                        if success else "Asset not found."
                    )

            elif choice == "2":
                result = search_asset(inventory, asset_id)
                print(
                    result if result is not None
                    else "Asset not found."
                )

            elif choice == "4":
                success = delete_asset(inventory, asset_id)
                print(
                    "Asset deleted."
                    if success else "Asset not found."
                )

        else:
            print("Invalid choice.")


def anomaly_menu():
    demonstrate_anomaly()
    demonstrate_budget()


def generator_menu():
    demonstrate_evaluation()
    demonstrate_generators()
    demonstrate_api()


def storage_menu(inventory):
    while True:
        print("\nMAINTENANCE RECORD STORAGE")
        print("1. Save asset inventory")
        print("2. Load saved records")
        print("3. Model promotion evaluation")
        print("0. Back")

        choice = input("Enter choice: ").strip()

        try:
            if choice == "0":
                return

            elif choice == "1":
                records = [
                    {
                        "asset_id": asset_id,
                        "name": name
                    }
                    for asset_id, name in inventory.items()
                ]

                save_records(DATA_FILE, records)
                print("Asset inventory saved successfully.")

            elif choice == "2":
                records = load_records(DATA_FILE)

                if not records:
                    print("No saved records.")

                for record in records:
                    print(record)

            elif choice == "3":
                demonstrate_promotion()

            else:
                print("Invalid choice.")

        except MaintenanceStorageError as error:
            print(error)


def display_menu():
    print("\n" + "=" * 60)
    print("MFG-CP-05 | PREDICTIVE MAINTENANCE")
    print("SPRINT 1 - ASSET CONDITION MONITORING")
    print("=" * 60)

    print("1.  Asset information and configuration")
    print("2.  Sensor readings and string utilities")
    print("3.  Maintenance calculation functions")
    print("4.  Asset inventory management")
    print("5.  Maintenance reports and collections")
    print("6.  Decorators and closures")
    print("7.  Asset and sensor objects")
    print("8.  Window features and threshold rules")
    print("9.  Anomaly detection and false alarm budget")
    print("10. Sensor health and work orders")
    print("11. Generators, API and model evaluation")
    print("12. Validation and maintenance record storage")
    print("0.  Exit")

    print("=" * 60)


def main():
    inventory = {
        "A001": "Hydraulic Pump",
        "A002": "Electric Motor"
    }

    actions = {
        "1": asset_information,
        "2": sensor_information,
        "3": maintenance_calculations,
        "4": lambda: inventory_menu(inventory),
        "5": demonstrate_collections,
        "6": demonstrate_decorators,
        "7": demonstrate_ingestion,
        "8": demonstrate_oop,
        "9": anomaly_menu,
        "10": demonstrate_workorders,
        "11": generator_menu,
        "12": lambda: storage_menu(inventory)
    }

    try:
        while True:
            display_menu()
            choice = input("Enter your choice: ").strip()

            if choice == "0":
                print("Application closed successfully.")
                break

            action = actions.get(choice)

            if action is None:
                print("Invalid choice. Please try again.")
                continue

            try:
                action()

            except (ValueError, OSError, MaintenanceStorageError) as error:
                print(f"Error: {error}")

            input("\nPress Enter to return to the main menu...")

    except (KeyboardInterrupt, EOFError):
        print("\nApplication closed.")


if __name__ == "__main__":
    main()
