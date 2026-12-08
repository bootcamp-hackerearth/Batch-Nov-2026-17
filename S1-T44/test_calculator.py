import pytest
from calculator import calculate, main


@pytest.fixture
def numbers():
    return 10, 5


def test_addition(numbers):
    a, b = numbers
    assert calculate(a, b, "+") == 15


@pytest.mark.parametrize("a,b,operator,expected", [
    (10, 5, "+", 15),
    (10, 5, "-", 5),
    (10, 5, "*", 50),
    (10, 5, "/", 2)
])
def test_calculator(a, b, operator, expected):
    assert calculate(a, b, operator) == expected


def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        calculate(10, 0, "/")


def test_invalid_operator():
    with pytest.raises(ValueError):
        calculate(10, 5, "%")


def test_cli(monkeypatch, capsys):
    inputs = iter(["10", "5", "+"])

    monkeypatch.setattr("builtins.input",
                        lambda prompt: next(inputs))

    main()

    output = capsys.readouterr().out

    assert "Result: 15.0" in output
    assert "Calculation completed" in output