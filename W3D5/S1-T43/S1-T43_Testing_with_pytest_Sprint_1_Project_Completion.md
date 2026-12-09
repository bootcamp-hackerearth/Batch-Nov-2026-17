# W3D5 – Testing with pytest & Sprint 1 Project Completion (S1-T43)


## 1. What Is It & Why Is It Used?
- **Testing:** Checking that code behaves as expected.
- **Unit test:** Tests one small function or unit in isolation.
- **Integration test:** Checks whether multiple parts work together.
- **pytest:** A Python testing framework that discovers and runs tests.
- **Assertion:** Checks an expected result, commonly with `assert`.
- **Fixture:** Reusable setup or test data provided to tests.
- **Parametrization:** Runs the same test logic with multiple input values.

## 2. Example
```python
def add(a, b):
    return a + b

def test_add():
    assert add(2, 3) == 5
```

Run tests:

```bash
python -m pytest -q
python -m pytest -v
```

## 3. Practical Application in MFG-CP-05
Tests check reading validation, feature calculations, threshold alerts, sensor health, false-alarm limits and work-order due dates. Testing each rule helps catch errors before the project is reviewed.


