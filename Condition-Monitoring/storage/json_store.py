
"""JSON persistence with separate files, context managers and error handling."""

import json
from pathlib import Path
from typing import Any

from exceptions.custom_exceptions import StorageError


# All JSON files are stored inside the data folder.
DATA_FOLDER = Path("data")

# Each data category has a separate JSON file.
DATA_FILES = {
    "assets": "assets.json",
    "sensors": "sensors.json",
    "readings": "readings.json",
    "alerts": "alerts.json",
    "failures": "failures.json",
    "work_orders": "work_orders.json",
    "model_versions": "model_versions.json",
}


def load_data(path: str = "data") -> dict[str, Any]:
    """Load records from separate JSON files."""

    data_folder = Path(path)
    data_folder.mkdir(parents=True, exist_ok=True)

    data: dict[str, Any] = {}

    try:
        for category, filename in DATA_FILES.items():

            file_path = data_folder / filename

            if not file_path.exists():
                data[category] = []
                continue

            with file_path.open("r", encoding="utf-8") as file:
                records = json.load(file)

            if not isinstance(records, list):
                raise StorageError(
                    f"{filename} must contain a JSON list."
                )

            data[category] = records

        return data

    except (OSError, json.JSONDecodeError) as exc:
        raise StorageError(
            f"Could not load project data: {exc}"
        ) from exc


def save_data(path: str, data: dict[str, Any]) -> None:
    """Save each data category into its own JSON file."""

    data_folder = Path(path)
    data_folder.mkdir(parents=True, exist_ok=True)

    try:
        for category, filename in DATA_FILES.items():

            file_path = data_folder / filename
            temporary_file = file_path.with_suffix(".json.tmp")

            records = data.get(category, [])

            with temporary_file.open("w", encoding="utf-8") as file:
                json.dump(
                    records,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    default=str
                )

            # Replace the original file after writing succeeds.
            temporary_file.replace(file_path)

    except (OSError, TypeError, ValueError) as exc:
        raise StorageError(
            f"Could not save project data: {exc}"
        ) from exc
