import pytest

from app import create_app
from app.config import Settings, load_settings


def test_settings_defaults_and_env_overrides():
    assert load_settings({}) == Settings(3, 1.3, 30, 14)
    custom = load_settings({"CONSECUTIVE_READINGS": "2", "TREND_FACTOR": "1.5",
                            "SILENT_MINUTES": "45", "DETECTION_WINDOW_DAYS": "7"})
    assert custom == Settings(2, 1.5, 45, 7)
    assert load_settings({"SILENT_MINUTES": "  "}).silent_minutes == 30

@pytest.mark.parametrize("env", [{"CONSECUTIVE_READINGS": "x"}, {"TREND_FACTOR": "abc"},
                                 {"SILENT_MINUTES": "0"}, {"DETECTION_WINDOW_DAYS": "-1"},
                                 {"TREND_FACTOR": "0"}])
def test_invalid_settings_fail_fast(env):
    with pytest.raises(ValueError):
        load_settings(env)


def test_create_app_reads_settings_from_environment(monkeypatch):
    monkeypatch.setenv("SILENT_MINUTES", "10")
    assert create_app("sqlite://").config["SETTINGS"].silent_minutes == 10
