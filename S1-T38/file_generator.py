from pathlib import Path

def read_file(filename):
    with open(filename, "r") as file:
        for line in file:
            yield line.strip()


filename = Path(__file__).parent / "sample_data.txt"

count = 0

for line in read_file(filename):
    count += 1

    if count <= 5:
        print(line)

print("Total records processed:", count)