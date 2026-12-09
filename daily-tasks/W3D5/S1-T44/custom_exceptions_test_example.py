import pytest
from condition_monitoring.workorders.create import create_work_order
from condition_monitoring.storage import StorageError, load_records

def test_storage_custom_exception_for_unknown_collection():
    with pytest.raises(StorageError):
        load_records("not_a_real_collection")

def test_work_order_rejects_alert_that_is_not_new():
    with pytest.raises(ValueError, match="Only a new alert"):
        create_work_order({"alert_id":"A1","status":"false_alarm"},
                          {"asset_id":"M1","criticality":"A"})
