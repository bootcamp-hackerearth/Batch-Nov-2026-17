# W1D3 – Python Setup, Variables & Data Types (S1-T07)

## 1. Python environment
Install Python 3.10 or later and an editor such as VS Code. A **virtual environment** isolates project dependencies:
```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 2. Variables and assignment
A variable is a name referring to a value. Python uses dynamic typing: the type belongs to the value, and a name can later refer to a value of another type.
```python
asset_id = "M-100"
vibration_rms = 5.8
sensor_online = True
```
Use descriptive `snake_case` names and constants in uppercase.

## 3. Core data types
- `str`: text such as an asset identifier.
- `int`: whole numbers such as minutes.
- `float`: measurements such as vibration in mm/s.
- `bool`: `True` or `False` flags.
- `None`: absence of a value.
- `list`, `tuple`, `dict`, `set`: collection types used later.

Check a value with `type(value)` and convert carefully with `float()` or `int()`. Conversion can raise `ValueError`.

## 4. Configuration example
```python
VIB_LIMIT_CLASS_II = 7.1
TEMP_LIMIT_C = 85.0
SILENT_MINUTES = 30
```
Keep settings in one configuration module. Read secrets or environment-specific values from `.env`, and add `.env` to `.gitignore`.

## 5. MFG-CP-05 use
A sensor value is a `float`, a sensor ID is a `str`, and the reading validity flag is a `bool`. Configuration constants prevent magic numbers from being repeated across detection modules.

## 6. Quick revision
Use a virtual environment, choose clear variable names, understand the value types, convert input safely and centralise configuration.
