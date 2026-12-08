# W3D4 - Exceptions, Context Managers & Type Hints

## Key Concepts

1. Exception Handling
   - Handles runtime errors without crashing the program.
   - try: Contains code that may raise an exception.
   - except: Handles the exception.
   - else: Executes when no exception occurs.
   - finally: Executes regardless of an exception.

2. Custom Exceptions
   - User-defined exceptions represent specific errors.
   - Created by inheriting from the Exception class.
   - The raise keyword triggers an exception.

3. Context Managers
   - Manage resources using the with statement.
   - Automatically close files after use.
   - Help prevent resource leaks.

4. JSON File Storage
   - JSON stores structured data in a file.
   - json.dump() writes data to a JSON file.
   - json.load() reads data from a JSON file.

5. Type Hints and mypy
   - Type hints specify expected variable, parameter
     and return types.
   - Improve code readability and maintainability.
   - mypy checks code for type-related errors.

## Application in MFG-CP-05

- Exception handling: Handle invalid sensor readings
  and data processing errors.
- Custom exceptions: Identify specific validation errors.
- Context managers: Safely open and close data files.
- JSON storage: Store structured sensor records.
- Type hints: Maintain consistent data types across
  sensor processing functions.

## Practical Example

```python
def validate_vibration(value: float) -> float:
    if value < 0 or value > 100:
        raise ValueError("Invalid vibration reading")

    return value

try:
    reading = validate_vibration(7.2)
except ValueError as error:
    print(error)
else:
    print("Valid reading:", reading)
finally:
    print("Validation completed")
```