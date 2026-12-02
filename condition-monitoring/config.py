import os

#setting default values for the configuration variables
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./condition_monitoring.db")
VIB_LIMIT_CLASS_II: float = _get_float("VIB_LIMIT_CLASS_II", 7.1)
VIB_LIMIT_CLASS_I: float = _get_float("VIB_LIMIT_CLASS_I", 4.5)
TEMP_LIMIT_C: float = _get_float("TEMP_LIMIT_C", 85.0)
ANOMALY_SCORE: float = _get_float("ANOMALY_SCORE", 0.70)
SILENT_MINUTES: int = _get_int("SILENT_MINUTES", 30)
STUCK_MINUTES: int = _get_int("STUCK_MINUTES", 60)
FALSE_ALARM_BUDGET_WEEK: int = _get_int("FALSE_ALARM_BUDGET_WEEK", 2)