import pytest
from pathlib import Path
from config import DATA_FILES


@pytest.fixture(autouse=True)
def clean_json_files():
    """Start each test with empty JSON collections and restore empty files after it."""
    for path in DATA_FILES.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("[]", encoding="utf-8")
    yield
    for path in DATA_FILES.values():
        path.write_text("[]", encoding="utf-8")
