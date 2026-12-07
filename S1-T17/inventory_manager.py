inventory = {}

while True:
    print("\nInventory Manager")
    print("1. Add item")
    print("2. Search item")
    print("3. Update item")
    print("4. Delete item")
    print("5. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        item_id = input("Enter item ID: ")

        if item_id in inventory:
            print("Item already exists")
        else:
            name = input("Enter item name: ")
            quantity = int(input("Enter quantity: "))
            price = float(input("Enter price: "))

            inventory[item_id] = {
                "name": name,
                "quantity": quantity,
                "price": price
            }

            print("Item added successfully")

    elif choice == "2":
        item_id = input("Enter item ID: ")

        if item_id in inventory:
            print(inventory[item_id])
        else:
            print("Item not found")

    elif choice == "3":
        item_id = input("Enter item ID: ")

        if item_id in inventory:
            inventory[item_id]["name"] = input("Enter new name: ")
            inventory[item_id]["quantity"] = int(input("Enter new quantity: "))
            inventory[item_id]["price"] = float(input("Enter new price: "))
            print("Item updated successfully")
        else:
            print("Item not found")

    elif choice == "4":
        item_id = input("Enter item ID: ")

        if item_id in inventory:
            del inventory[item_id]
            print("Item deleted successfully")
        else:
            print("Item not found")

    elif choice == "5":
        break

    else:
        print("Invalid choice")