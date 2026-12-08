# W1D3 – Python Setup, Variables & Data Types (S1-T07)


## 1. What Is It & Why Is It Used?
- **Python:** A high-level, interpreted programming language with readable syntax. It is used for scripting, automation, data processing and application development.
- **Python interpreter:** Runs Python source code.
- **VS Code:** A code editor. The Python extension adds Python running, debugging and IntelliSense support.
- **Virtual environment (`.venv`):** Keeps project dependencies separate from other Python projects.
- **Variables:** Names that refer to values. Python is dynamically typed, so a variable's type is determined at runtime.
- **Data types:** Describe the kind of value and the operations that can be performed on it.

## 2. Setup and First Program
Check the installation:

```bash
python --version
python -m pip --version
```

Create and run `hello.py`:

```python
print("Hello, Python!")
```

```bash
python hello.py
```

Create a virtual environment on Windows:

```bash
python -m venv .venv
```

## 3. Variables and Common Data Types
```python
asset_id = "M-101"           # str: machine identifier
reading_count = 12           # int: whole number
temperature = 78.5           # float: decimal measurement
is_valid = True              # bool: validation result
indicators = ["vibration", "temperature", "current"]  # list
asset = {"asset_id": "M-101", "criticality": "A"}     # dict
```

- `int`: Whole numbers.
- `float`: Decimal numbers.
- `str`: Text.
- `bool`: `True` or `False`.
- `list`: Ordered, mutable collection.
- `tuple`: Ordered, immutable collection.
- `set`: Collection of unique values.
- `dict`: Key-value pairs.
- `None`: Represents no value.

Use `type(value)` to inspect a value's type. Use `int()`, `float()` and `str()` for type conversion when the input is compatible.

## 4. Practical Application in MFG-CP-05
Sensor readings contain identifiers such as `asset_id` and `sensor_id` as strings, measured values as numbers, timestamps as strings or datetime objects, and validation state as a Boolean. Configuration values such as vibration and temperature limits should use numeric types so comparisons work correctly.

