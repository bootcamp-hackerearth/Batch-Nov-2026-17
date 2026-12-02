class Asset:
    def __init__(self, asset_id, name, machine_class,
                 criticality, installed_on):
        self.asset_id = asset_id.strip().upper()
        self.name = name.strip().title()
        self.machine_class = machine_class.strip().upper()
        self.criticality = criticality.strip().upper()
        self.installed_on = installed_on.strip()


class Sensor:
    def __init__(self, sensor_id, asset_id, indicator, unit):
        self.sensor_id = sensor_id.strip().upper()
        self.asset_id = asset_id.strip().upper()
        self.indicator = indicator.strip().lower()
        self.unit = unit.strip()


if __name__ == "__main__":
    asset = Asset(
        " a001 ",
        " hydraulic pump ",
        "ii",
        "a",
        "2025-01-15"
    )

    sensors = [
        Sensor(" s001 ", "a001", "VIBRATION_RMS", "mm/s"),
        Sensor(" s002 ", "a001", "TEMPERATURE", "C"),
        Sensor(" s003 ", "a001", "CURRENT", "A")
    ]

    print("ASSET DETAILS")
    print(f"Asset ID: {asset.asset_id}")
    print(f"Name: {asset.name}")
    print(f"Machine Class: {asset.machine_class}")
    print(f"Criticality: {asset.criticality}")
    print(f"Installed On: {asset.installed_on}")

    print("\nSENSOR DETAILS")

    sensor_count = 0

    for sensor in sensors:
        if sensor.asset_id == asset.asset_id:
            print(f"{sensor.sensor_id} | "
                  f"{sensor.indicator} | {sensor.unit}")
            sensor_count += 1

    print(f"\nTotal Sensors: {sensor_count}")
