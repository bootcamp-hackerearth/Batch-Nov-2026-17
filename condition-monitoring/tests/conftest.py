from datetime import datetime
import pytest
from models.entities import Asset, Alert


@pytest.fixture
def now():
    return datetime.fromisoformat(
        "2026-12-01T10:00:00+05:30"
    )


@pytest.fixture
def asset():
    return Asset(
        "A001", "Hydraulic Pump",
        "II", "A", "2025-01-15"
    )


@pytest.fixture
def alert(now):
    return Alert(
        "ALT001", "A001", "threshold",
        "vibration_rms", now.isoformat(),
        status="confirmed"
    )


@pytest.fixture
def inventory():
    return {
        "A001": "Hydraulic Pump",
        "A002": "Electric Motor"
    }
