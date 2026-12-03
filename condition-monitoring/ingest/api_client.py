import requests

def fetch_json(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def demonstrate_api():
    print("\nHTTP DATA RETRIEVAL")

    url = "https://httpbin.org/json"

    try:
        data = fetch_json(url)

        print("JSON received successfully.")
        print("Available fields:", list(data.keys()))

    except (requests.RequestException, ValueError) as error:
        print("Unable to retrieve JSON:", error)


if __name__ == "__main__":
    demonstrate_api()
