"""Application settings for MFG-CP-05."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

# The Sprint 1 CLI uses JSON files. DATABASE_URL is retained as a configuration
DATABASE_URL = os.getenv("DATABASE_URL", "json://data")

VIB_LIMIT_CLASS_II = float(os.getenv("VIB_LIMIT_CLASS_II", "7.1"))
VIB_LIMIT_CLASS_I = float(os.getenv("VIB_LIMIT_CLASS_I", "4.5"))
TEMP_LIMIT_C = float(os.getenv("TEMP_LIMIT_C", "85"))
ANOMALY_SCORE = float(os.getenv("ANOMALY_SCORE", "0.70"))
SILENT_MINUTES = int(os.getenv("SILENT_MINUTES", "30"))
STUCK_MINUTES = int(os.getenv("STUCK_MINUTES", "60"))
AUTO_CLOSE_HOURS = 24
# Sensor sampling contract (TDD: 1 Hz or better). Window coverage, stuck detection and
# 24-hour recovery all use one rule: no gap longer than one sampling interval.
SAMPLE_INTERVAL_SECONDS = float(os.getenv("SAMPLE_INTERVAL_SECONDS", "1"))
FALSE_ALARM_BUDGET_WEEK = int(os.getenv("FALSE_ALARM_BUDGET_WEEK", "2"))

DATA_FILES = {
    "reviews": DATA_DIR / "reviews.json",
    "windows": DATA_DIR / "windows.json",
    "assets": DATA_DIR / "assets.json",
    "readings": DATA_DIR / "readings.json",
    "alerts": DATA_DIR / "alerts.json",
    "failures": DATA_DIR / "failures.json",
    "work_orders": DATA_DIR / "work_orders.json",
    "model_versions": DATA_DIR / "model_versions.json",
}
