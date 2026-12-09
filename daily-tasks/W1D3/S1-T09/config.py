"""Central settings for MFG-CP-05.

Environment variables override safe development defaults. Put local credentials
in an ignored .env file; never commit that file.
"""
from pathlib import Path
import os


def _load_local_env() -> None:
    """Load simple KEY=VALUE entries from the project .env file."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_local_env()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/condition")
VIB_LIMIT_CLASS_II = float(os.getenv("VIB_LIMIT_CLASS_II", "7.1"))
VIB_LIMIT_CLASS_I = float(os.getenv("VIB_LIMIT_CLASS_I", "4.5"))
TEMP_LIMIT_C = float(os.getenv("TEMP_LIMIT_C", "85"))
ANOMALY_SCORE = float(os.getenv("ANOMALY_SCORE", "0.70"))
SILENT_MINUTES = int(os.getenv("SILENT_MINUTES", "30"))
STUCK_MINUTES = int(os.getenv("STUCK_MINUTES", "60"))
FALSE_ALARM_BUDGET_WEEK = int(os.getenv("FALSE_ALARM_BUDGET_WEEK", "2"))

# Plausibility ranges used by F-01. They are validation limits, not alarm limits.
VALID_RANGES = {
    "vibration_rms": (0.0, 100.0),
    "temperature": (-40.0, 250.0),
    "current": (0.0, 2000.0),
}
