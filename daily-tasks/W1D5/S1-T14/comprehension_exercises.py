# Ten list/dict/set comprehension exercises with expected outputs.

numbers = list(range(1, 11))
# 1. Squares
squares = [n*n for n in numbers]
# 2. Even numbers
evens = [n for n in numbers if n % 2 == 0]
# 3. Odd numbers multiplied by 10
odd_tens = [n*10 for n in numbers if n % 2]
# 4. Upper-case names
names = ["asha", "bala", "chen"]
upper_names = [name.upper() for name in names]
# 5. Word lengths
word_lengths = {word:len(word) for word in names}
# 6. Unique word initials
initials = {word[0].upper() for word in names}
# 7. Number labels
labels = ["even" if n % 2 == 0 else "odd" for n in numbers]
# 8. Flatten a nested list
matrix = [[1,2], [3,4], [5,6]]
flattened = [value for row in matrix for value in row]
# 9. Filter valid readings
readings = [{"value":5,"valid":True},{"value":-1,"valid":False}]
valid_values = [r["value"] for r in readings if r["valid"]]
# 10. Asset-to-criticality mapping
assets = [{"asset_id":"M1","criticality":"A"},{"asset_id":"M2","criticality":"B"}]
criticality_map = {a["asset_id"]:a["criticality"] for a in assets}

if __name__ == "__main__":
    for name, value in list(globals().items()):
        if name in {"squares","evens","odd_tens","upper_names","word_lengths",
                    "initials","labels","flattened","valid_values","criticality_map"}:
            print(f"{name}: {value}")
