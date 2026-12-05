from datetime import datetime, date

class Asset:
    def __init__(self, asset_id, name, machine_class,
                 criticality, installed_on):
        self.asset_id = asset_id.strip().upper()
        self.name = name.strip().title()
        self.machine_class = machine_class.strip().upper()
        self.criticality = criticality.strip().upper()

        installation_date = datetime.strptime(
            installed_on.strip(), "%Y-%m-%d"
        ).date()

        if installation_date > date.today():
            raise ValueError(
                "Installation date cannot be in the future"
            )

        self.installed_on = installation_date.isoformat()

class Sensor:
    def __init__(self, sensor_id, asset_id, indicator, unit):
        self.sensor_id = sensor_id.strip().upper()
        self.asset_id = asset_id.strip().upper()
        self.indicator = indicator.strip().lower()
        self.unit = unit.strip()

class Reading:
    def __init__(self, sensor_id, ts, value, valid):
        self.sensor_id = sensor_id.strip().upper()
        self.ts = ts
        self.value = value
        self.valid = valid

    def get_primary_key(self):
        return (self.sensor_id, self.ts)


class WindowFeature:
    def __init__(self, asset_id, window_end,
                 vibration_rms, vibration_peak,
                 vibration_kurtosis, temperature_mean,
                 temperature_slope, current_mean,
                 anomaly_score):
        self.asset_id = asset_id.strip().upper()
        self.window_end = window_end
        self.vibration_rms = vibration_rms
        self.vibration_peak = vibration_peak
        self.vibration_kurtosis = vibration_kurtosis
        self.temperature_mean = temperature_mean
        self.temperature_slope = temperature_slope
        self.current_mean = current_mean
        self.anomaly_score = anomaly_score



class Alert:
    VALID_TYPES = (
        "threshold",
        "anomaly",
        "sensor_silent",
        "sensor_stuck"
    )

    VALID_STATUSES = (
        "new",
        "confirmed",
        "false_alarm",
        "auto_closed"
    )

    def __init__(self, alert_id, asset_id, type,
                 indicator, raised_at, status="new",
                 work_order_id=None, reviewed_by=None):

        alert_type = type.strip().lower()
        alert_status = status.strip().lower()

        if alert_type not in self.VALID_TYPES:
            raise ValueError(
                f"Invalid alert type: {alert_type}"
            )

        if alert_status not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid alert status: {alert_status}"
            )

        self.alert_id = alert_id.strip().upper()
        self.asset_id = asset_id.strip().upper()
        self.type = alert_type
        self.indicator = indicator.strip().lower()
        self.raised_at = raised_at
        self.status = alert_status
        self.work_order_id = work_order_id
        self.reviewed_by = reviewed_by

class FailureEvent:
    def __init__(self, failure_id, asset_id,
                 failed_at, failure_mode):
        self.failure_id = failure_id.strip().upper()
        self.asset_id = asset_id.strip().upper()
        self.failed_at = failed_at
        self.failure_mode = failure_mode.strip().lower()

class ModelVersion:
    def __init__(self, version, trained_on_to,
                 threshold, recall_at_budget,
                 precision_test, median_lead_hours,
                 promoted):
        self.version = version.strip()
        self.trained_on_to = trained_on_to
        self.threshold = threshold
        self.recall_at_budget = recall_at_budget
        self.precision_test = precision_test
        self.median_lead_hours = median_lead_hours
        self.promoted = promoted


def get_valid_values(readings):
    return [
        reading.value
        for reading in readings
        if reading.valid
    ]


def display_readings():
    readings = [
        Reading("S001", "2026-11-20T10:00:00+05:30", 5.2, True),
        Reading("S001", "2026-11-20T10:00:01+05:30", 6.1, True),
        Reading("S001", "2026-11-20T10:00:02+05:30", -2.0, False)
    ]

    print("\nREADING DETAILS")

    for reading in readings:
        print(f"Key: {reading.get_primary_key()}")
        print(f"Value: {reading.value}")
        print(f"Valid: {reading.valid}")

    valid_values = get_valid_values(readings)

    print(f"\nValid Values: {valid_values}")
    print(f"Valid Reading Count: {len(valid_values)}")

    feature = WindowFeature(
        "A001",
        "2026-11-20T11:00:00+05:30",
        5.2,
        6.8,
        3.1,
        65.0,
        0.5,
        12.4,
        0.35
    )

    print("\nWINDOW FEATURE DETAILS")
    print(f"Asset ID: {feature.asset_id}")
    print(f"Window End: {feature.window_end}")
    print(f"Vibration RMS: {feature.vibration_rms}")
    print(f"Vibration Peak: {feature.vibration_peak}")
    print(f"Vibration Kurtosis: {feature.vibration_kurtosis}")
    print(f"Temperature Mean: {feature.temperature_mean}")
    print(f"Temperature Slope: {feature.temperature_slope}")
    print(f"Current Mean: {feature.current_mean}")
    print(f"Anomaly Score: {feature.anomaly_score}")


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
    display_readings()
