import json
from pathlib import Path

filename = Path(__file__).parent / "data.json"


def save_data(data: dict[str, str]) -> None:
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


def load_data() -> dict[str, str]:
    with open(filename, "r") as file:
        data: dict[str, str] = json.load(file)
        return data


name = input("Enter student name: ")
course = input("Enter course: ")

student = {
    "name": name,
    "course": course
}

save_data(student)

print("Data saved successfully")

saved_data = load_data()

print("\nStored data:")
print("Name:", saved_data["name"])
print("Course:", saved_data["course"])