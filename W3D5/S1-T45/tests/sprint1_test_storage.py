import pytest
from condition_monitoring.storage import load_records, save_records, StorageError

def test_json_collection_round_trip():
    save_records("assets", [{"asset_id":"A1"}])
    assert load_records("assets") == [{"asset_id":"A1"}]

def test_unknown_collection_raises():
    with pytest.raises(StorageError):
        load_records("unknown")
