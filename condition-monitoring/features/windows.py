from collections import Counter, defaultdict, namedtuple
from statistics import mean
from models.entities import Alert, ModelVersion, WindowFeature
from datetime import datetime
from models.entities import Reading
from ingest.validity import is_valid_reading

def count_characters(asset_name):
    return Counter(asset_name.lower())

def count_alert_types(alerts):
    return Counter(alert.type for alert in alerts)

def group_alerts_by_asset(alerts):
    grouped_alerts = defaultdict(list)

    for alert in alerts:
        grouped_alerts[alert.asset_id].append(alert.type)

    return grouped_alerts

def count_report_words(file_path):
    with open(file_path, "r", encoding="utf-8") as report:
        words = report.read().lower().split()

    return Counter(words).most_common(10)

AssetSummary = namedtuple(
    "AssetSummary",
    ["asset_id", "alert_count"]
)

def create_leaderboard(alerts):
    asset_counts = Counter(
        alert.asset_id for alert in alerts
    )

    leaderboard = [
        AssetSummary(asset_id, count)
        for asset_id, count in asset_counts.items()
    ]

    return sorted(
        leaderboard,
        key=lambda asset: asset.alert_count,
        reverse=True
    )

def demonstrate_collections():

    alerts = [
        Alert("ALT001", "A001", "threshold",
              "vibration_rms", "2026-11-24T10:00:00+05:30"),

        Alert("ALT002", "A002", "anomaly",
              "temperature", "2026-11-24T10:10:00+05:30"),

        Alert("ALT003", "A001", "threshold",
              "temperature", "2026-11-24T10:20:00+05:30"),

        Alert("ALT004", "A003", "sensor_silent",
              "current", "2026-11-24T10:30:00+05:30"),

        Alert("ALT005", "A001", "anomaly",
              "vibration_rms", "2026-11-24T10:40:00+05:30"),

        Alert("ALT006", "A002", "threshold",
              "temperature", "2026-11-24T10:50:00+05:30")
    ]

    print("\nCHARACTER FREQUENCY")
    print(count_characters("Pump"))

    print("\nALERT TYPE FREQUENCY")
    alert_counts = count_alert_types(alerts)

    for alert_type, count in alert_counts.items():
        print(f"{alert_type}: {count}")

    print("\nALERTS GROUPED BY ASSET")
    grouped_alerts = group_alerts_by_asset(alerts)

    for asset_id, alert_types in grouped_alerts.items():
        print(f"{asset_id}: {alert_types}")

    print("\nTOP 10 MAINTENANCE REPORT WORDS")

    for word, count in count_report_words(
        "data/maintenance_report.txt"
    ):
        print(f"{word}: {count}")

    print("\nASSET ALERT LEADERBOARD")

    leaderboard = create_leaderboard(alerts)

    for asset in leaderboard:
        print(f"{asset.asset_id}: {asset.alert_count}")

    print("\nMODEL VERSION - SAMPLE VALUES")

    model = ModelVersion(
        "v1.0",
        "2026-11-24T00:00:00+05:30",
        0.70,
        0.85,
        0.90,
        48.0,
        False
    )

    for key, value in vars(model).items():
        print(f"{key}: {value}")


def calculate_kurtosis(values):
    if not values:
        return None

    average = mean(values)

    variance = mean(
        (value - average) ** 2 for value in values
    )

    if variance == 0:
        return None

    fourth_moment = mean(
        (value - average) ** 4 for value in values
    )

    return fourth_moment / variance ** 2


def calculate_temperature_slope(hours, temperatures):
    if len(hours) != len(temperatures):
        raise ValueError("Hours and temperatures must match")

    if len(hours) < 2:
        return None

    mean_hour = mean(hours)
    mean_temperature = mean(temperatures)

    numerator = sum(
        (hour - mean_hour) * (temperature - mean_temperature)
        for hour, temperature in zip(hours, temperatures)
    )

    denominator = sum(
        (hour - mean_hour) ** 2 for hour in hours
    )

    if denominator == 0:
        return None

    return numerator / denominator


def calculate_window_features(
    asset_id, window_end, vibration_values,
    temperature_values, current_values, temperature_hours
):
    return WindowFeature(
        asset_id=asset_id,
        window_end=window_end,
        vibration_rms=mean(vibration_values)
        if vibration_values else None,
        vibration_peak=max(vibration_values)
        if vibration_values else None,
        vibration_kurtosis=calculate_kurtosis(vibration_values),
        temperature_mean=mean(temperature_values)
        if temperature_values else None,
        temperature_slope=calculate_temperature_slope(
            temperature_hours, temperature_values
        ),
        current_mean=mean(current_values)
        if current_values else None,
        anomaly_score=None
    )


def demonstrate_window_features():
    print("WINDOW FEATURE CALCULATIONS")

    feature = calculate_window_features(
        asset_id="A001",
        window_end="2026-11-27T11:00:00+05:30",
        vibration_values=[5.0, 6.0, 7.0, 8.0],
        temperature_values=[60.0, 62.0, 64.0, 66.0],
        current_values=[12.0, 13.0, 14.0, 15.0],
        temperature_hours=[0.0, 0.25, 0.5, 0.75]
    )

    for key, value in vars(feature).items():
        if isinstance(value, float):
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")

def calculate_valid_window_features(
    asset_id: str,
    window_end: str,
    vibration_readings: list[Reading],
    temperature_readings: list[Reading],
    current_readings: list[Reading]
) -> WindowFeature:

    vibration_values = [
        reading.value
        for reading in vibration_readings
        if reading.valid
        and is_valid_reading("vibration_rms", reading.value)
    ]

    valid_temperatures = [
        reading
        for reading in temperature_readings
        if reading.valid
        and is_valid_reading("temperature", reading.value)
    ]

    temperature_values = [
        reading.value for reading in valid_temperatures
    ]

    temperature_hours = []

    if valid_temperatures:
        start = datetime.fromisoformat(
            valid_temperatures[0].ts
        )

        temperature_hours = [
            (
                datetime.fromisoformat(reading.ts) - start
            ).total_seconds() / 3600
            for reading in valid_temperatures
        ]

    current_values = [
        reading.value
        for reading in current_readings
        if reading.valid
    ]

    return calculate_window_features(
        asset_id,
        window_end,
        vibration_values,
        temperature_values,
        current_values,
        temperature_hours
    )

if __name__ == "__main__":
    demonstrate_collections()