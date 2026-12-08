from collections import defaultdict

students = [
    ("CSE", "A"),
    ("IT", "B"),
    ("CSE", "C"),
    ("IT", "D")
]

groups = defaultdict(list)

for department, name in students:
    groups[department].append(name)

for department, names in groups.items():
    print(department, ":", names)