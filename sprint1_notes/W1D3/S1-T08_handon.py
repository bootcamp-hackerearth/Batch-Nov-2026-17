"""S1-T08 | Day 3 hands-on: Python variables, data types and a simple calculator."""
import sys

# --- 1. Variables and type() -------------------------------------------------
name = "Pump-01"        # str
vibration = 4.2         # float (mm/s)
cycles = 1200           # int
running = True          # bool
spare = None            # NoneType

for value in (name, vibration, cycles, running, spare):
    print(f"{value!r:12} -> {type(value).__name__}")

# --- 2. Type conversion (values from .env always arrive as str) --------------
print(int("30") + 5)          # 35
print(float("7.1") * 2)       # 14.2
print(str(85) + " C")         # '85 C'
print(bool(0), bool("x"))     # False True

# --- 3. Calculator -----------------------------------------------------------
def calculate(a: float, op: str, b: float):
    """Return a <op> b, or an error message string for bad input."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return "cannot divide by zero" if b == 0 else a / b
    return f"unknown operator {op!r}"


def interactive() -> None:
    a = float(input("First number: "))
    op = input("Operator (+ - * /): ").strip()
    b = float(input("Second number: "))
    print("Result:", calculate(a, op, b))


if __name__ == "__main__":
    for a, op, b in [(6, "+", 3), (6, "-", 3), (6, "*", 3), (6, "/", 3), (6, "/", 0), (6, "%", 3)]:
        print(f"{a} {op} {b} =", calculate(a, op, b))
    if "--interactive" in sys.argv:
        interactive()
