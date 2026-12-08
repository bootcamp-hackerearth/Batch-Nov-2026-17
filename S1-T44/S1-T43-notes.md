# W3D5 - Testing with pytest & Sprint 1 Project Completion

## Key Concepts

1. Unit Testing and pytest
   - Unit testing verifies individual functions.
   - pytest is a Python testing framework.
   - Test files usually start with test_.
   - assert checks whether actual results match
     expected results.

2. Fixtures
   - Fixtures provide reusable test data or objects.
   - Defined using @pytest.fixture.
   - Reduce repeated setup code across tests.

3. Parametrized Testing
   - Uses @pytest.mark.parametrize.
   - Runs the same test with multiple inputs
     and expected outputs.
   - Reduces duplicate test functions.

4. Exception Testing
   - pytest.raises verifies that a specific
     exception is raised.
   - Helps test invalid inputs and error handling.

5. Project Documentation and Completion
   - README explains the project, setup and execution.
   - A demo demonstrates implemented functionality.
   - Git tags identify important project milestones.
   - All required tests should pass before submission.

## Application in MFG-CP-05

- Unit testing: Verify individual sensor processing
  and validation functions.
- Fixtures: Provide reusable sample sensor readings.
- Parametrized testing: Test multiple vibration
  and temperature values.
- Exception testing: Verify invalid input handling.
- Documentation: Explain implementation and testing.
- Git tags: Mark Sprint 1 completion.

## Practical Example

```python
import pytest

def validate_vibration(value):
    if value < 0 or value > 100:
        raise ValueError("Invalid reading")

    return value

def test_valid_reading():
    assert validate_vibration(7.2) == 7.2

def test_invalid_reading():
    with pytest.raises(ValueError):
        validate_vibration(-5)
```