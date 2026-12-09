import pytest
from pathlib import Path
import condition_monitoring.storage as storage

@pytest.fixture(autouse=True)
def isolated_json_store(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path / "data")
