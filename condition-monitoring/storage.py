import json
from pathlib import Path
from typing import Any

class MaintenanceStorageError(Exception):
    pass

def save_records(
    file_path: Path,
    records: list[dict[str, Any]]
) -> None:

    try:
        with file_path.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=4)

    except (OSError, TypeError) as error:
        raise MaintenanceStorageError(
            f"Unable to save records: {error}"
        ) from error


def load_records(
    file_path: Path
) -> list[dict[str, Any]]:

    try:
        with file_path.open("r", encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list) or not all(
            isinstance(record, dict) for record in records
        ):
            raise MaintenanceStorageError(
                "Expected a list of maintenance records"
            )

        return records

    except (OSError, json.JSONDecodeError) as error:
        raise MaintenanceStorageError(
            f"Unable to load records: {error}"
        ) from error


def demonstrate_storage() -> None:
    print("EXCEPTIONS AND FILE HANDLING")

    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "maintenance_records.json"
    )

    records = [
        {
            "asset_id": "A001",
            "indicator": "vibration_rms",
            "value": 5.2,
            "valid": True
        },
        {
            "asset_id": "A002",
            "indicator": "temperature",
            "value": 65.0,
            "valid": True
        }
    ]

    try:
        save_records(file_path, records)
        loaded_records = load_records(file_path)

    except MaintenanceStorageError as error:
        print(error)

    else:
        print("Records saved successfully.")
        print("Records loaded successfully.")

        for record in loaded_records:
            print(record)

    finally:
        print("Storage operation completed.")


if __name__ == "__main__":
    demonstrate_storage()
