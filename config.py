"""Settings, read from the environment (.env). Nothing secret is written in the code."""
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/condition_db")
DATASET_FILE = BASE_DIR / "sql" / "dataset.sql"

AS_OF_TIME = datetime.fromisoformat(os.getenv("AS_OF_TIME", "2026-06-30 10:00:00"))
CONSECUTIVE_READINGS = int(os.getenv("CONSECUTIVE_READINGS", "3"))
TREND_FACTOR = float(os.getenv("TREND_FACTOR", "1.3"))
SILENT_MINUTES = int(os.getenv("SILENT_MINUTES", "30"))
DETECTION_WINDOW_DAYS = int(os.getenv("DETECTION_WINDOW_DAYS", "14"))

VIB_LIMIT_CLASS_II = float(os.getenv("VIB_LIMIT_CLASS_II", "7.1"))
VIB_LIMIT_CLASS_I = float(os.getenv("VIB_LIMIT_CLASS_I", "4.5"))
TEMP_LIMIT = float(os.getenv("TEMP_LIMIT", "85"))

# Fixed by the data: one reading every 10 minutes. The trend rule compares the last
# 6 readings (1 hour) with the 144 before them (24 hours).
READING_STEP_MINUTES = 10
TREND_HOUR_READINGS = 6
TREND_DAY_READINGS = 144
