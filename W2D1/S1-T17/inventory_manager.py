"""Dictionary-backed inventory manager with CRUD operations."""
class InventoryManager:
    def __init__(self):
        self.items: dict[str, dict] = {}
    def add(self, item_id: str, name: str, quantity: int, price: float) -> None:
        if item_id in self.items: raise ValueError("Item ID already exists")
        if quantity < 0 or price < 0: raise ValueError("Quantity and price must be non-negative")
        self.items[item_id] = {"name":name, "quantity":quantity, "price":price}
    def search(self, item_id: str) -> dict | None:
        return self.items.get(item_id)
    def update(self, item_id: str, **changes) -> None:
        if item_id not in self.items: raise KeyError(item_id)
        allowed = {"name","quantity","price"}
        if set(changes)-allowed: raise ValueError("Unsupported field")
        self.items[item_id].update(changes)
    def delete(self, item_id: str) -> bool:
        return self.items.pop(item_id, None) is not None

if __name__ == "__main__":
    stock = InventoryManager()
    stock.add("P-01","Bearing",10,250.0)
    print(stock.search("P-01"))
    stock.update("P-01", quantity=8)
    print(stock.search("P-01"))
    print("Deleted:", stock.delete("P-01"))
