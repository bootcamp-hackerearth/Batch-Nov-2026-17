"""S1-T38 | Day 13 hands-on: generators, itertools.islice, large files, requests."""
import sys
import tempfile
from itertools import islice
from pathlib import Path


def even_numbers(limit: int):
    """Yield even numbers up to limit (inclusive)."""
    for n in range(0, limit + 1):
        if n % 2 == 0:
            yield n


def fibonacci():
    """Infinite Fibonacci generator."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def read_lines(path: str):
    """Yield stripped lines one by one (never loads the whole file)."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")


def fetch_json(url: str, timeout: int = 5):
    """Call an API with requests; returns parsed JSON or None on failure."""
    try:
        import requests
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:              # network down or requests not installed
        print("request failed:", exc)
        return None


if __name__ == "__main__":
    print(list(even_numbers(10)))
    print(list(islice(fibonacci(), 10)))
    gen_expr = (n * n for n in range(5))
    print(sum(gen_expr))
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "big.txt"
        p.write_text("\n".join(f"line {i}" for i in range(1000)))
        first_three = list(islice(read_lines(str(p)), 3))
        print(first_three)
    if "--online" in sys.argv:
        print(fetch_json("https://jsonplaceholder.typicode.com/todos/1"))
