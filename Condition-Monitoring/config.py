"""Central configuration for the predictive-maintenance demo."""
from dataclasses import dataclass
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "data"
)
VIB_LIMIT_CLASS_II = float(os.getenv("VIB_LIMIT_CLASS_II", "7.1"))
VIB_LIMIT_CLASS_I = float(os.getenv("VIB_LIMIT_CLASS_I", "4.5"))
TEMP_LIMIT_C = float(os.getenv("TEMP_LIMIT_C", "85"))
ANOMALY_SCORE = float(os.getenv("ANOMALY_SCORE", "0.70"))
SILENT_MINUTES = int(os.getenv("SILENT_MINUTES", "30"))
STUCK_MINUTES = int(os.getenv("STUCK_MINUTES", "60"))
FALSE_ALARM_BUDGET_WEEK = int(os.getenv("FALSE_ALARM_BUDGET_WEEK", "2"))
WINDOW_MINUTES = int(os.getenv("WINDOW_MINUTES", "60"))
WINDOW_STEP_MINUTES = int(os.getenv("WINDOW_STEP_MINUTES", "10"))
CONSECUTIVE_WINDOWS = int(os.getenv("CONSECUTIVE_WINDOWS", "3"))

@dataclass(frozen=True)
class Settings:
    database_url: str = DATABASE_URL
    vib_limit_class_ii: float = VIB_LIMIT_CLASS_II
    vib_limit_class_i: float = VIB_LIMIT_CLASS_I
    temp_limit_c: float = TEMP_LIMIT_C
    anomaly_score: float = ANOMALY_SCORE
    silent_minutes: int = SILENT_MINUTES
    stuck_minutes: int = STUCK_MINUTES
    false_alarm_budget_week: int = FALSE_ALARM_BUDGET_WEEK
    window_minutes: int = WINDOW_MINUTES
    window_step_minutes: int = WINDOW_STEP_MINUTES
    consecutive_windows: int = CONSECUTIVE_WINDOWS

SETTINGS = Settings()
