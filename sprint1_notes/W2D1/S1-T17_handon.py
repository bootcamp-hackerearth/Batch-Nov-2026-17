"""S1-T17 | Day 6 hands-on: lists/tuples/sets/dicts, copy vs reference, inventory manager."""

# --- list operations and copy vs reference -----------------------------------
readings = [2.1, 2.4, 7.4]
readings.append(3.0)
readings.insert(0, 1.9)
readings.remove(7.4)
readings.sort()
print(readings, readings[1:3], readings[-1])

alias = readings            # same list (reference)
copy = readings.copy()      # new list
alias.append(99)
print("original:", readings, "| copy:", copy)

# --- tuples ------------------------------------------------------------------
key = ("S1", "2026-12-01T10:00")
print(key[0])

# --- sets on two student-ID lists --------------------------------------------
class_a = [101, 102, 103, 104]
class_b = [103, 104, 105]
a, b = set(class_a), set(class_b)
print("in both:", a & b)
print("in either:", a | b)
print("only A:", a - b)
print("in exactly one:", a ^ b)

# --- inventory manager with a dict -------------------------------------------
inventory = {}


def add_item(name: str, qty: int, price: float) -> None:
    if name in inventory:
        inventory[name]["qty"] += qty
    else:
        inventory[name] = {"qty": qty, "price": price}


def remove_item(name: str) -> None:
    inventory.pop(name, None)


def update_qty(name: str, qty: int) -> None:
    inventory[name]["qty"] = qty


def low_stock(limit: int = 5) -> list:
    return [n for n, d in inventory.items() if d["qty"] < limit]


def total_value() -> float:
    return sum(d["qty"] * d["price"] for d in inventory.values())


if __name__ == "__main__":
    add_item("bearing", 10, 12.5)
    add_item("grease", 3, 4.0)
    add_item("bearing", 5, 12.5)
    update_qty("grease", 2)
    print(inventory)
    print("low stock:", low_stock())
    print("total value:", total_value())
    remove_item("grease")
    print(list(inventory))
