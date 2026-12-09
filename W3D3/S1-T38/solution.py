from itertools import islice
from pathlib import Path
import requests

def even_numbers(limit):
    number = 0
    while number <= limit:
        yield number
        number += 2

def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a+b

def read_lines(path):
    with Path(path).open(encoding="utf-8") as file:
        for line in file:
            yield line.rstrip("\n")

def fetch_users():
    url = "https://jsonplaceholder.typicode.com/users"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        for user in response.json():
            print(user.get("id"), user.get("name"), user.get("email"))
    except requests.RequestException as error:
        print(f"API request failed: {error}")
    except ValueError as error:
        print(f"Response was not valid JSON: {error}")

if __name__ == "__main__":
    print(list(even_numbers(10)))
    print(list(islice(fibonacci(), 10)))
    fetch_users()
