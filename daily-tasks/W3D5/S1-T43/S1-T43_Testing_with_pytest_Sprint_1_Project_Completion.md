# W3D5 – Testing with pytest & Sprint 1 Project Completion (S1-T43)

## 1. Why testing matters
A unit test checks one small behaviour in isolation. Tests catch regressions when code changes and provide executable evidence that acceptance criteria are met.

## 2. pytest basics
A test file is commonly named `test_*.py`; a test function starts with `test_`.
```python
def add(a, b):
    return a + b

def test_add():
    assert add(2, 3) == 5
```
Run tests with:
```bash
python -m pytest -q
```

## 3. Fixtures and parametrization
A **fixture** prepares reusable test data:
```python
import pytest

@pytest.fixture
def sample_reading():
    return {"sensor_id": "S-101", "value": 4.8}
```
`@pytest.mark.parametrize` runs one test against multiple input cases.

## 4. Exceptions and CLI testing
Use `pytest.raises(ExpectedError)` to check that invalid input raises the expected exception. Use `monkeypatch` or `capsys` to isolate file paths, replace input and inspect printed output.

## 5. MFG-CP-05 test plan
Test valid and invalid readings, timestamp parsing, feature math, threshold persistence, Isolation Forest training gates, anomaly scores, sensor health, false-alarm budgets, work-order due dates, evaluation metrics and CLI flows.

## 6. Definition of Done
The Sprint 1 scope is implemented, acceptance criteria are mapped to tests, the full test suite passes, README/setup steps are clear, no secrets or cache files are committed, and the branch is ready for review.

## 7. Quick revision
Tests are executable specifications. Keep them deterministic, isolate storage and time, test edge cases and run the complete suite before pushing.
