"""Small JSON repository for the Sprint 1 CLI implementation."""
import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
COLLECTIONS = {
    "assets", "sensors", "readings", "windows", "alerts",
    "failures", "model_versions", "work_orders"
}

class StorageError(Exception):
    """Raised when a collection cannot be safely read or written."""

def load_records(name: str) -> list[dict[str, Any]]:
    if name not in COLLECTIONS:
        raise StorageError(f"Unknown data collection: {name}")
    path = DATA_DIR / f"{name}.json"
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StorageError(f"Could not read {path.name}: {exc}") from exc
    if not isinstance(data, list):
        raise StorageError(f"{path.name} must contain a JSON list")
    return data

def save_records(name: str, records: list[dict[str, Any]]) -> None:
    if name not in COLLECTIONS:
        raise StorageError(f"Unknown data collection: {name}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / f"{name}.json"
    try:
        path.write_text(json.dumps(records, indent=4), encoding="utf-8")
    except OSError as exc:
        raise StorageError(f"Could not write {path.name}: {exc}") from exc
