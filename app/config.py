"""Runtime settings (TDD section 19). DATABASE_URL and AS_OF_TIME are read in create_app."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    consecutive_readings: int = 3      # CONSECUTIVE_READINGS (R-02)
    trend_factor: float = 1.3          # TREND_FACTOR (R-03)
    silent_minutes: int = 30           # SILENT_MINUTES (R-04)
    detection_window_days: int = 14    # DETECTION_WINDOW_DAYS (R-08)

    def __post_init__(self):
        for name in ("consecutive_readings", "silent_minutes", "detection_window_days"):
            if self.__dict__[name] < 1:
                raise ValueError(f"{name.upper()} must be at least 1")
        if self.trend_factor <= 0:
            raise ValueError("TREND_FACTOR must be greater than 0")


def load_settings(env=None):
    """Build Settings from environment variables, falling back to the section 19 defaults."""
    env = os.environ if env is None else env
    defaults = Settings()

    def get(name, cast, default):
        raw = env.get(name)
        if raw is None or not raw.strip():
            return default
        try:
            return cast(raw.strip())
        except ValueError:
            raise ValueError(f"{name} must be a {cast.__name__}, got {raw!r}") from None

    return Settings(
        consecutive_readings=get("CONSECUTIVE_READINGS", int, defaults.consecutive_readings),
        trend_factor=get("TREND_FACTOR", float, defaults.trend_factor),
        silent_minutes=get("SILENT_MINUTES", int, defaults.silent_minutes),
        detection_window_days=get("DETECTION_WINDOW_DAYS", int, defaults.detection_window_days),
    )
