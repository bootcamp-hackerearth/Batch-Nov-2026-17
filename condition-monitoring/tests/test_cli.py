import pytest
import main


def provide_inputs(monkeypatch, values):
    answers = iter(values)

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt="": next(answers)
    )


def test_display_menu(capsys):
    main.display_menu()

    output = capsys.readouterr().out

    assert "MFG-CP-05" in output
    assert "12." in output
    assert "0.  Exit" in output


def test_asset_information(monkeypatch, capsys):
    provide_inputs(
        monkeypatch,
        ["a003", "compressor", "II", "A", "2025-01-15"]
    )

    main.asset_information()

    output = capsys.readouterr().out

    assert "A003" in output
    assert "Compressor" in output
    assert "7.1 mm/s" in output


def test_invalid_asset(monkeypatch):
    provide_inputs(
        monkeypatch,
        ["A001", "Pump", "III", "A", "2025-01-15"]
    )

    with pytest.raises(ValueError):
        main.asset_information()


def test_sensor_information(monkeypatch, capsys):
    provide_inputs(
        monkeypatch,
        ["S001", "A001", "vibration_rms", "-2"]
    )

    main.sensor_information()

    assert "Valid: False" in capsys.readouterr().out


def test_maintenance_calculations(monkeypatch, capsys):
    provide_inputs(
        monkeypatch,
        ["A001", "5,-1,7,1000"]
    )

    main.maintenance_calculations()

    output = capsys.readouterr().out

    assert "Mean vibration RMS: 6.0" in output
    assert "Peak vibration: 7.0" in output


def test_inventory_menu(monkeypatch, inventory, capsys):
    provide_inputs(
        monkeypatch,
        [
            "1", "A003", "Compressor",
            "2", "A003",
            "3", "A003", "Air Compressor",
            "5",
            "4", "A003",
            "0"
        ]
    )

    main.inventory_menu(inventory)

    assert "A003" not in inventory

    output = capsys.readouterr().out

    assert "Asset added." in output
    assert "Asset updated." in output
    assert "Asset deleted." in output


def test_storage_menu(
    monkeypatch, tmp_path, inventory, capsys
):
    path = tmp_path / "records.json"

    monkeypatch.setattr(main, "DATA_FILE", path)

    provide_inputs(
        monkeypatch,
        ["1", "2", "3", "0"]
    )

    main.storage_menu(inventory)

    assert path.exists()

    output = capsys.readouterr().out

    assert "Asset inventory saved successfully." in output
    assert "Hydraulic Pump" in output
    assert "Eligible for promotion:" in output


def test_anomaly_menu(capsys):
    main.anomaly_menu()

    output = capsys.readouterr().out

    assert "ANOMALY ALERT CHECK" in output
    assert "BUDGET-AWARE" in output


def test_generator_menu(monkeypatch, capsys):
    monkeypatch.setattr(
        main, "demonstrate_api",
        lambda: print("Mock API")
    )

    main.generator_menu()

    output = capsys.readouterr().out

    assert "GENERATOR-BASED" in output
    assert "Mock API" in output


def test_invalid_menu_choice(monkeypatch, capsys):
    provide_inputs(monkeypatch, ["99", "0"])

    main.main()

    output = capsys.readouterr().out

    assert "Invalid choice" in output
    assert "Application closed successfully." in output


def test_invalid_numeric_input(monkeypatch, capsys):
    provide_inputs(
        monkeypatch,
        ["3", "A001", "abc", "", "0"]
    )

    main.main()

    output = capsys.readouterr().out

    assert "Error:" in output
    assert "Application closed successfully." in output


@pytest.mark.parametrize(
    "choice,function",
    [
        ("1", "asset_information"),
        ("2", "sensor_information"),
        ("3", "maintenance_calculations"),
        ("4", "inventory_menu"),
        ("5", "demonstrate_collections"),
        ("6", "demonstrate_decorators"),
        ("7", "demonstrate_ingestion"),
        ("8", "demonstrate_oop"),
        ("9", "anomaly_menu"),
        ("10", "demonstrate_workorders"),
        ("11", "generator_menu"),
        ("12", "storage_menu")
    ]
)
def test_menu_dispatch(monkeypatch, choice, function):
    calls = []

    monkeypatch.setattr(
        main, function,
        lambda *args: calls.append(function)
    )

    provide_inputs(
        monkeypatch,
        [choice, "", "0"]
    )

    main.main()

    assert calls == [function]


def test_exit(monkeypatch, capsys):
    provide_inputs(monkeypatch, ["0"])

    main.main()

    assert "Application closed successfully." in (
        capsys.readouterr().out
    )
