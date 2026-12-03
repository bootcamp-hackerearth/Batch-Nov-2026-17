"""Optional practice client for a public API. Not required for offline CLI use."""
from typing import Any
import requests

def fetch_public_sample(url: str = "https://jsonplaceholder.typicode.com/todos/1", timeout: float = 5.0) -> dict[str, Any]:
    """Fetch a demo JSON response with timeout and HTTP status validation."""
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"API request failed: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("Expected the API to return a JSON object")
    return payload
