from models.entities import Alert
from storage import save_records, load_records


def test_alert_string_and_equality():
    first = Alert("AL1", "A1", "threshold", "vibration", "2026-01-01T10:00:00")
    second = Alert("AL1", "A2", "anomaly", "temperature", "2026-01-01T11:00:00")
    assert "AL1" in str(first)
    assert first == second


def test_json_storage_round_trip():
    save_records("assets", [{"asset_id": "A1"}])
    assert load_records("assets") == [{"asset_id": "A1"}]


def test_cli_has_fourteen_actions_plus_exit():
    from main import menu_actions
    assert len(menu_actions()) == 14
    assert menu_actions()["14"][0] == "Generate model evaluation report"