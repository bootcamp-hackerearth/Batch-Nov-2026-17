"""Even/Fibonacci generators, lazy file reader and safe requests example."""
from itertools import islice
from pathlib import Path
from collections.abc import Iterator

def even_numbers(stop: int) -> Iterator[int]:
    for number in range(0, stop+1, 2): yield number

def fibonacci() -> Iterator[int]:
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a+b

def read_lines(path: str) -> Iterator[str]:
    with Path(path).open(encoding="utf-8") as file:
        for line in file: yield line.rstrip("\n")

def fetch_public_posts(limit: int = 3) -> list[dict]:
    import requests
    try:
        response = requests.get("https://jsonplaceholder.typicode.com/posts",
                                timeout=10)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list): raise ValueError("Expected a JSON list")
        return [{"id":row["id"],"title":row["title"]} for row in data[:limit]]
    except requests.RequestException as error:
        print(f"API request failed: {error}")
        return []

if __name__ == "__main__":
    print(list(even_numbers(10)))
    print(list(islice(fibonacci(), 10)))
    sample = Path("large_sample.txt"); sample.write_text("one\ntwo\nthree\n")
    print(list(read_lines(str(sample))))
    print(fetch_public_posts())
