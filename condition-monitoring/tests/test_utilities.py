import pytest

from decorators import (
    reading_multiplier,
    log_call,
    timed,
    retry,
    calculate_average,
    validate_reading,
    demonstrate_decorators
)

from storage import (
    save_records,
    load_records,
    MaintenanceStorageError,
    demonstrate_storage
)


def test_closure():
    double = reading_multiplier(2)
    triple = reading_multiplier(3)

    assert double(5) == 10
    assert triple(5) == 15


def test_logging_decorator(capsys):
    @log_call
    def reading():
        return 5.2

    assert reading() == 5.2
    assert reading.__name__ == "reading"
    assert "Executing:" in capsys.readouterr().out


def test_timing_decorator(capsys):
    @timed
    def reading():
        return 5.2

    assert reading() == 5.2

    assert "Execution time:" in (
        capsys.readouterr().out
    )


def test_retry():
    attempts = []

    @retry(max_attempts=3)
    def reading():
        attempts.append(1)

        if len(attempts) < 3:
            raise ValueError("Temporary failure")

        return 5.2

    assert reading() == 5.2
    assert len(attempts) == 3


def test_invalid_retry():
    with pytest.raises(ValueError):
        retry(0)


def test_average():
    assert calculate_average(
        [5, 6, 7]
    ) == pytest.approx(6)


def test_validate_reading():
    assert validate_reading(5.2) == 5.2

    with pytest.raises(ValueError):
        validate_reading(-1)


def test_decorator_demo(capsys):
    demonstrate_decorators()

    assert "CLOSURE" in capsys.readouterr().out


def test_json_round_trip(tmp_path):
    path = tmp_path / "records.json"

    records = [
        {"asset_id": "A001", "value": 5.2}
    ]

    save_records(path, records)

    assert load_records(path) == records


def test_empty_storage(tmp_path):
    path = tmp_path / "records.json"

    save_records(path, [])

    assert load_records(path) == []


@pytest.mark.parametrize(
    "content",
    ["invalid json", "{}", "[1, 2]"]
)
def test_invalid_storage(tmp_path, content):
    path = tmp_path / "records.json"

    path.write_text(content, encoding="utf-8")

    with pytest.raises(MaintenanceStorageError):
        load_records(path)


def test_missing_storage(tmp_path):
    with pytest.raises(MaintenanceStorageError):
        load_records(tmp_path / "missing.json")


def test_invalid_save(tmp_path):
    path = tmp_path / "missing" / "records.json"

    with pytest.raises(MaintenanceStorageError):
        save_records(path, [])


def test_storage_demo(tmp_path, monkeypatch, capsys):
    import storage

    monkeypatch.setattr(
        storage, "__file__",
        str(tmp_path / "storage.py")
    )

    (tmp_path / "data").mkdir()

    demonstrate_storage()

    assert "Records saved successfully." in (
        capsys.readouterr().out
    )


def test_load_env_file(tmp_path, monkeypatch):
    import os
    from config import _load_env_file

    monkeypatch.delenv(
        "TEST_MFG_ASSET", raising=False
    )

    path = tmp_path / ".env"

    path.write_text(
        "TEST_MFG_ASSET=A001\n",
        encoding="utf-8"
    )

    _load_env_file(path)

    assert os.environ["TEST_MFG_ASSET"] == "A001"


def test_missing_env_file(tmp_path):
    from config import _load_env_file

    assert _load_env_file(
        tmp_path / "missing.env"
    ) is None


def test_env_comments_and_whitespace(tmp_path, monkeypatch):
    import os
    from config import _load_env_file

    monkeypatch.delenv(
        "TEST_MFG_SENSOR", raising=False
    )

    path = tmp_path / ".env"

    path.write_text(
        "\n"
        "# Sensor configuration\n"
        "invalid_line\n"
        " TEST_MFG_SENSOR = S001 \n",
        encoding="utf-8"
    )

    _load_env_file(path)

    assert os.environ["TEST_MFG_SENSOR"] == "S001"


def test_existing_environment_value(tmp_path, monkeypatch):
    import os
    from config import _load_env_file

    monkeypatch.setenv(
        "TEST_MFG_LIMIT", "7.1"
    )

    path = tmp_path / ".env"

    path.write_text(
        "TEST_MFG_LIMIT=4.5\n",
        encoding="utf-8"
    )

    _load_env_file(path)

    assert os.environ["TEST_MFG_LIMIT"] == "7.1"


def test_env_value_containing_equals(tmp_path, monkeypatch):
    import os
    from config import _load_env_file

    monkeypatch.delenv(
        "TEST_MFG_REFERENCE", raising=False
    )

    path = tmp_path / ".env"

    path.write_text(
        "TEST_MFG_REFERENCE=asset=A001\n",
        encoding="utf-8"
    )

    _load_env_file(path)

    assert os.environ["TEST_MFG_REFERENCE"] == "asset=A001"
