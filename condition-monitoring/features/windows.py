from collections import Counter, defaultdict, namedtuple
from models.entities import Alert, ModelVersion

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


if __name__ == "__main__":
    demonstrate_collections()