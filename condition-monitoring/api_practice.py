"""Optional Sprint 1 requests-library exercise; not required by the CLI."""

import requests


def fetch_public_users() -> list[dict]:
    response = requests.get("https://jsonplaceholder.typicode.com/users", timeout=5)
    response.raise_for_status()
    users = response.json()
    return [{"id": user["id"], "name": user["name"]} for user in users]


if __name__ == "__main__":
    try:
        for user in fetch_public_users()[:5]:
            print(f"{user['id']}: {user['name']}")
    except requests.RequestException as error:
        print(f"Could not reach the practice API: {error}")
