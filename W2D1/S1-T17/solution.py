class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, item_id, name, quantity, price):
        if item_id in self.items: raise ValueError("Item already exists")
        if quantity < 0 or price < 0: raise ValueError("Quantity and price cannot be negative")
        self.items[item_id] = {"name":name, "quantity":quantity, "price":price}

    def search(self, item_id):
        return self.items.get(item_id)

    def update(self, item_id, **changes):
        if item_id not in self.items: raise KeyError("Item not found")
        allowed = {"name", "quantity", "price"}
        if set(changes) - allowed: raise ValueError("Unsupported field")
        self.items[item_id].update(changes)

    def delete(self, item_id):
        if item_id not in self.items: raise KeyError("Item not found")
        del self.items[item_id]

def collection_demo():
    original = [1,2,3]
    reference = original
    copied = original.copy()
    reference.append(4)
    return original, copied

def student_id_operations(first, second):
    a, b = set(first), set(second)
    return {"both":a & b, "all":a | b, "only_first":a-b, "symmetric_difference":a ^ b}

if __name__ == "__main__":
    stock = Inventory()
    stock.add("P01", "Bearing", 12, 250.0)
    print(stock.search("P01"))
    stock.update("P01", quantity=15)
    print(stock.items)
    print(student_id_operations(["S1","S2"], ["S2","S3"]))
