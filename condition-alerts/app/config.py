import os
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal


@dataclass(frozen=True)
class RuleSettings:
    consecutive_readings: int = 3
    trend_factor: Decimal = Decimal("1.3")
    silent_minutes: int = 30
    detection_window_days: int = 14

    @classmethod
    def from_env(cls) -> "RuleSettings":
        """Load and validate rule settings from the environment."""
        settings = cls(
            int(os.getenv("CONSECUTIVE_READINGS", "3")),
            Decimal(os.getenv("TREND_FACTOR", "1.3")),
            int(os.getenv("SILENT_MINUTES", "30")),
            int(os.getenv("DETECTION_WINDOW_DAYS", "14")),
        )
        if (
            settings.consecutive_readings < 1
            or settings.silent_minutes < 1
            or settings.detection_window_days < 1
            or not settings.trend_factor.is_finite()
            or settings.trend_factor <= 0
        ):
            raise ValueError("Invalid rule configuration")
        return settings


def utc_datetime(value: str) -> datetime:
    """Convert an ISO timestamp to naive UTC."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    JSON_SORT_KEYS = False


class DevelopmentConfig(Config):
    pass


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True


CONFIGS = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
