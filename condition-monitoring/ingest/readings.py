from models.entities import Sensor, Reading, get_valid_values
from ingest.validity import is_valid_reading

class SensorIngestion:
    instance_count = 0

    def __init__(self, sensor):
        self.sensor = sensor
        self.readings = []
        SensorIngestion.instance_count += 1

    @classmethod
    def from_string(cls, sensor_details):
        sensor_id, asset_id, indicator, unit = (
            sensor_details.split(",")
        )

        sensor = Sensor(
            sensor_id, asset_id, indicator, unit
        )

        return cls(sensor)

    @staticmethod
    def validate(indicator, value):
        return is_valid_reading(indicator, value)

    def ingest(self, timestamp, value):
        valid = self.validate(
            self.sensor.indicator, value
        )

        reading = Reading(
            self.sensor.sensor_id,
            timestamp,
            value,
            valid
        )
        self.readings.append(reading)
        return reading

    def valid_values(self):
        return get_valid_values(self.readings)

    def display_readings(self):
        print(f"\nSensor: {self.sensor.sensor_id}")
        print(f"Asset: {self.sensor.asset_id}")
        print(f"Indicator: {self.sensor.indicator}")

        for reading in self.readings:
            print(
                f"{reading.ts} | "
                f"{reading.value} {self.sensor.unit} | "
                f"Valid: {reading.valid}"
            )
        print("Valid values:", self.valid_values())


class ReadingBuffer:
    def __init__(self):
        self.readings = []
        self.history = []

    def add(self, reading):
        self.readings.append(reading)
        self.history.append(
            ("Added", reading.get_primary_key())
        )

    def remove(self):
        if not self.readings:
            raise ValueError("Reading buffer is empty")

        reading = self.readings.pop()

        self.history.append(
            ("Removed", reading.get_primary_key())
        )

        return reading

    def display_history(self):
        for operation, key in self.history:
            print(f"{operation}: {key}")


def demonstrate_ingestion():
    print("DAY 9 - CLASSES AND OBJECTS")

    vibration = SensorIngestion(
        Sensor("S001", "A001", "vibration_rms", "mm/s")
    )

    temperature = SensorIngestion.from_string(
        "S002,A001,temperature,C"
    )

    current = SensorIngestion.from_string(
        "S003,A001,current,A"
    )

    timestamps = [
        "2026-11-26T10:00:00+05:30",
        "2026-11-26T10:00:01+05:30",
        "2026-11-26T10:00:02+05:30"
    ]

    for timestamp, value in zip(
        timestamps, [5.2, 6.1, -1.0]
    ):
        vibration.ingest(timestamp, value)

    for timestamp, value in zip(
        timestamps, [65.0, 66.0, 151.0]
    ):
        temperature.ingest(timestamp, value)

    for timestamp, value in zip(
        timestamps, [12.4, 12.6, 12.8]
    ):
        current.ingest(timestamp, value)

    print("\nSENSOR INGESTION")

    for ingestion in [vibration, temperature, current]:
        ingestion.display_readings()

    print(
        "\nIngestion objects created:",
        SensorIngestion.instance_count
    )

    print("\nREADING BUFFER")

    buffer = ReadingBuffer()

    buffer.add(vibration.readings[0])
    buffer.add(vibration.readings[1])

    removed = buffer.remove()

    print("Removed reading:", removed.value)
    print("Remaining readings:", len(buffer.readings))

    print("\nOPERATION HISTORY")
    buffer.display_history()

    buffer.remove()

    try:
        buffer.remove()
    except ValueError as error:
        print(error)

if __name__ == "__main__":
    demonstrate_ingestion()