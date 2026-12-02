import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///mfg_cp05.db"
)

# Vibration limits (mm/s)
VIB_LIMIT_CLASS_II = 7.1
VIB_LIMIT_CLASS_I = 4.5

# Temperature limit (Celsius)
TEMP_LIMIT_C = 85.0

# Anomaly detection threshold
ANOMALY_SCORE = 0.70

# Sensor health configuration (minutes)
SILENT_MINUTES = 30
STUCK_MINUTES = 60
FALSE_ALARM_BUDGET_WEEK = 2
