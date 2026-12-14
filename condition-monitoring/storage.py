"""Read and write the application's small JSON data files."""

import json
from pathlib import Path
from typing import Any

from config import DATA_FILES, DATA_DIR


class StorageError(Exception):
    """Raised when application data cannot be read or written."""


def load_records(name: str) -> list[dict[str, Any]]:
    if name not in DATA_FILES:
        raise StorageError(f"Unknown data collection: {name}")
    path: Path = DATA_FILES[name]
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise StorageError(f"{path.name} must contain a JSON list.")
        return data
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as error:
        raise StorageError(f"{path.name} contains invalid JSON.") from error


def save_records(name: str, records: list[dict[str, Any]]) -> None:
    if name not in DATA_FILES:
        raise StorageError(f"Unknown data collection: {name}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        payload = json.dumps(records, indent=4, allow_nan=False)
        with DATA_FILES[name].open("w", encoding="utf-8") as file:
            file.write(payload)
    except OSError as error:
        raise StorageError(f"Could not save {name} data.") from error
