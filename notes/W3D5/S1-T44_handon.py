"""S1-T44 | Day 15 hands-on: pytest with a fixture, parametrize, raises.

Run with:   pytest S1-T44_handon.py -v      (pass the file name explicitly)
"""
import pytest


class InvalidInputError(ValueError):
    pass


def calculate(a: float, op: str, b: float) -> float:
    ops = {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b}
    if op not in ops:
        raise InvalidInputError(f"unknown operator {op!r}")
    return ops[op]()


def main(argv: list) -> str:
    """Tiny CLI: ['6', '+', '3'] -> '9.0'."""
    if len(argv) != 3:
        raise InvalidInputError("usage: <a> <op> <b>")
    try:
        a, b = float(argv[0]), float(argv[2])
    except ValueError as exc:
        raise InvalidInputError("operands must be numbers") from exc
    return str(calculate(a, argv[1], b))


# ------------------------------- tests ---------------------------------------
@pytest.fixture
def sample_args():
    return ["6", "+", "3"]


def test_cli_returns_result(sample_args):
    assert main(sample_args) == "9.0"


@pytest.mark.parametrize("a, op, b, expected", [
    (6, "+", 3, 9), (6, "-", 3, 3), (6, "*", 3, 18), (6, "/", 3, 2),
])
def test_calculate(a, op, b, expected):
    assert calculate(a, op, b) == expected


def test_unknown_operator_raises():
    with pytest.raises(InvalidInputError):
        calculate(1, "%", 2)


def test_divide_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        calculate(1, "/", 0)


def test_bad_operand_message():
    with pytest.raises(InvalidInputError, match="numbers"):
        main(["x", "+", "1"])
