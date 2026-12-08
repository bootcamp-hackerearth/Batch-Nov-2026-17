import requests

url = "https://jsonplaceholder.typicode.com/users"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    users = response.json()

    print("API request successful")
    print("Status code:", response.status_code)

    for user in users[:3]:
        print("\nName:", user["name"])
        print("Email:", user["email"])
        print("City:", user["address"]["city"])

except requests.exceptions.RequestException as error:
    print("API request failed:", error)