"""Environment configuration and the small Sprint 1 rule dictionary."""
import os
from dotenv import load_dotenv
from flask import current_app

load_dotenv()

# The revised specification says limits are read from the threshold table.
# This dictionary documents expected physical ranges and fixed rule settings;
# threshold values themselves remain database-owned.



class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root@localhost:3306/condition_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AS_OF_TIME = os.getenv("AS_OF_TIME", "2026-06-30T10:00:00")
    CONSECUTIVE_READINGS = int(os.getenv("CONSECUTIVE_READINGS", "3"))
    TREND_FACTOR = float(os.getenv("TREND_FACTOR", "1.3"))
    SILENT_MINUTES = int(os.getenv("SILENT_MINUTES", "30"))
    DETECTION_WINDOW_DAYS = int(os.getenv("DETECTION_WINDOW_DAYS", "14"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
    JSON_SORT_KEYS = False



SETTING_DEFAULTS = {
    "CONSECUTIVE_READINGS": 3,
    "TREND_FACTOR": 1.3,
    "SILENT_MINUTES": 30,
    "DETECTION_WINDOW_DAYS": 14,
}


def setting(name):
    """Read a rule setting from the Flask config, falling back to the default."""
    return current_app.config.get(name, SETTING_DEFAULTS[name])

def current_rule_settings():
    """Rule settings in effect (from .env, with TDD §19 defaults)."""
    names = ["CONSECUTIVE_READINGS", "TREND_FACTOR", "SILENT_MINUTES", "DETECTION_WINDOW_DAYS"]
    return {name: setting(name) for name in names}