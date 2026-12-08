# W3D3 - Generators & the requests Library

## Key Concepts

1. Generators
   - Generators produce values one at a time.
   - They use the yield keyword instead of return.
   - They pause execution and resume when the next
     value is requested.
   - They are useful for memory-efficient processing.

2. itertools.islice
   - Extracts a specific range of values from an iterator.
   - Useful for retrieving a limited number of values
     from an infinite generator.

3. File Processing with Generators
   - Generators allow files to be processed line by line.
   - Avoid loading the entire file into memory.
   - Useful when working with large datasets.

4. requests Library
   - An external Python library for making HTTP requests.
   - requests.get() retrieves data from an API.
   - response.json() converts a JSON response into
     Python data.

5. API Error Handling
   - raise_for_status() checks for HTTP errors.
   - try-except handles request failures.
   - timeout prevents indefinite waiting for a response.

## Application in MFG-CP-05

- Generators: Process continuous sensor readings.
- islice: Retrieve a limited number of sensor readings.
- File processing: Read large historical sensor datasets
  without loading the entire file into memory.
- requests: Retrieve data from external HTTP APIs.
- Error handling: Handle API connection failures.

## Practical Example

```python
def sensor_readings():
    readings = [4.2, 5.6, 7.3, 8.1]

    for reading in readings:
        yield reading

for value in sensor_readings():
    print(f"Vibration: {value} mm/s")
```