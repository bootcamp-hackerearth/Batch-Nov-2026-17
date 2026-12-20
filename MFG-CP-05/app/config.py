"""Environment configuration and the small Sprint 1 rule dictionary."""
import os
from dotenv import load_dotenv

load_dotenv()

# The revised specification says limits are read from the threshold table.
# This dictionary documents expected physical ranges and fixed rule settings;
# threshold values themselves remain database-owned.
RULE_CONFIG = {
    "physical_ranges": {
        "vibration_rms": (0, 100),
        "temperature": (-20, 150),
        "current": (0, 500),
    },
    "consecutive_readings": 3,
    "reading_interval_minutes": 10,
    "trend_recent_readings": 6,
    "trend_previous_readings": 144,
    "trend_factor": 1.3,
    "silent_minutes": 30,
    "detection_window_days": 14,
}


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root@localhost:3306/condition_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AS_OF_TIME = os.getenv("AS_OF_TIME", "2026-06-30T10:00:00")
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
    JSON_SORT_KEYS = False
