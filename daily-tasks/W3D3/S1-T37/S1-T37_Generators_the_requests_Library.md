# W3D3 – Generators & the requests Library (S1-T37)

## 1. Generators
A generator produces values one at a time instead of building the entire result in memory. A function containing `yield` returns a generator iterator.
```python
def even_numbers(limit: int):
    for number in range(0, limit + 1, 2):
        yield number
```
Each `next()` call resumes the function until the next `yield`. Generators are useful for large files and streaming data.

## 2. Generator expressions
A generator expression uses parentheses:
```python
squares = (number * number for number in range(1_000_000))
```
It computes values as they are requested.

## 3. requests library
`requests` makes HTTP calls:
```python
import requests

response = requests.get("https://api.github.com", timeout=10)
response.raise_for_status()
data = response.json()
```
Use a timeout, check HTTP errors and handle connection failures. Do not send secrets in source code.

## 4. MFG-CP-05 use
A generator can stream large reading files line by line. An HTTP client may later retrieve telemetry from an external API, while the core ingestion function remains testable with local sample records.

## 5. Quick revision
`yield` produces lazy values, generator expressions save memory, `requests.get` performs an HTTP GET, `raise_for_status` detects HTTP errors and timeouts prevent waiting forever.
