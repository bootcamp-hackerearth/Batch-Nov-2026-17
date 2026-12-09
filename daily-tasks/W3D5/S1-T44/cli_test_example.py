from condition_monitoring.cli import run
import pytest

def test_cli_exits_cleanly(monkeypatch, capsys):
    inputs = iter(["0"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))
    run()
    output = capsys.readouterr().out
    assert "Goodbye" in output

@pytest.mark.parametrize("choice", ["99", ""])
def test_cli_handles_invalid_menu_choice(monkeypatch, capsys, choice):
    inputs = iter([choice, "0"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))
    run()
    output = capsys.readouterr().out
    assert "valid menu option" in output
