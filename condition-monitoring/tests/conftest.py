import pytest
import config
import storage


@pytest.fixture(autouse=True)
def clean_json_files(tmp_path, monkeypatch):
    """Isolate test data from actual application records."""
    test_data_dir = tmp_path / "data"
    test_data_dir.mkdir()

    for name, original_path in list(config.DATA_FILES.items()):
        test_path = test_data_dir / original_path.name
        test_path.write_text("[]", encoding="utf-8")

        monkeypatch.setitem(
            config.DATA_FILES, name, test_path
        )

    monkeypatch.setattr(config, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(storage, "DATA_DIR", test_data_dir)
