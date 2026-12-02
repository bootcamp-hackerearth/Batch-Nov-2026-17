from models.entities import Alert, FailureEvent


def add_asset(inventory, asset_id, name):
    if asset_id in inventory:
        return False

    inventory[asset_id] = name
    return True


def search_asset(inventory, asset_id):
    return inventory.get(asset_id)


def update_asset(inventory, asset_id, name):
    if asset_id not in inventory:
        return False

    inventory[asset_id] = name
    return True


def delete_asset(inventory, asset_id):
    if asset_id not in inventory:
        return False

    del inventory[asset_id]
    return True


def demonstrate_records():
    print("DAY 6 - DATA STRUCTURES")

    print("\nLIST OPERATIONS")

    asset_ids = ["A001", "A002"]

    asset_ids.append("A003")
    print("After append:", asset_ids)

    asset_ids.insert(1, "A004")
    print("After insert:", asset_ids)

    asset_ids.remove("A004")
    print("After remove:", asset_ids)

    print("First asset:", asset_ids[0])
    print("Total assets:", len(asset_ids))

    print("\nCOPY VS REFERENCE")

    reference = asset_ids
    copied_assets = asset_ids.copy()

    asset_ids.append("A005")

    print("Original:", asset_ids)
    print("Reference:", reference)
    print("Copy:", copied_assets)

    print("\nTUPLES")

    alert_types = (
        "threshold",
        "anomaly",
        "sensor_silent",
        "sensor_stuck"
    )

    alert_statuses = (
        "new",
        "confirmed",
        "false_alarm",
        "auto_closed"
    )

    failure_modes = (
        "bearing",
        "imbalance",
        "misalignment",
        "lubrication",
        "other"
    )

    print("Alert types:", alert_types)
    print("Alert statuses:", alert_statuses)
    print("Failure modes:", failure_modes)
    print("Valid failure mode:", "bearing" in failure_modes)

    print("\nSET OPERATIONS")

    alerted_assets = {"A001", "A002"}
    failed_assets = {"A001", "A003"}

    print("Union:", sorted(alerted_assets | failed_assets))
    print("Intersection:", sorted(alerted_assets & failed_assets))
    print("Difference:", sorted(alerted_assets - failed_assets))
    print("Symmetric difference:",
          sorted(alerted_assets ^ failed_assets))

    print("\nASSET INVENTORY")

    inventory = {
        "A001": "Hydraulic Pump",
        "A002": "Electric Motor"
    }

    print("Initial inventory:", inventory)

    add_asset(inventory, "A003", "Compressor")
    print("After add:", inventory)

    print("Search A001:", search_asset(inventory, "A001"))

    update_asset(inventory, "A002", "Induction Motor")
    print("After update:", inventory)

    delete_asset(inventory, "A003")
    print("After delete:", inventory)

    print("\nALERT DETAILS")

    alert = Alert(
        "ALT001",
        "A001",
        "threshold",
        "vibration_rms",
        "2026-11-23T10:30:00+05:30"
    )

    for key, value in vars(alert).items():
        print(f"{key}: {value}")

    print("\nFAILURE EVENT DETAILS")

    failure = FailureEvent(
        "F001",
        "A001",
        "2026-11-23T14:30:00+05:30",
        "bearing"
    )

    for key, value in vars(failure).items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    demonstrate_records()