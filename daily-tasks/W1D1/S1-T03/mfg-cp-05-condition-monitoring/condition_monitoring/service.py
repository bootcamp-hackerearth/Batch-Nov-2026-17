"""Application services connecting ingestion, analysis and maintenance workflows."""
from datetime import datetime, timezone
from pathlib import Path
import pickle
from uuid import uuid4

from .storage import load_records, save_records, DATA_DIR
from .models import Asset, Sensor
from .ingest.readings import ingest_readings
from .features.windows import calculate_window_features
from .detection.thresholds import detect_threshold_alerts
from .detection.health import check_sensor_health
from .detection.anomaly import train_asset_model, score_window, anomaly_alerts
from .models_eval.evaluate import evaluate_model
from .budget.false_alarms import apply_false_alarm_budget
from .workorders.create import create_work_order
from .config import ANOMALY_SCORE


def add_asset(asset: Asset) -> None:
    rows = load_records("assets")
    if any(row["asset_id"] == asset.asset_id for row in rows):
        raise ValueError("Asset ID already exists")
    if asset.asset_class not in {"I", "II"}:
        raise ValueError("Machine class must be I or II")
    if asset.criticality not in {"A", "B", "C"}:
        raise ValueError("Criticality must be A, B or C")
    rows.append(asset.to_dict())
    save_records("assets", rows)


def add_sensor(sensor: Sensor) -> None:
    assets = load_records("assets")
    if not any(asset["asset_id"] == sensor.asset_id for asset in assets):
        raise ValueError("Sensor must belong to an existing asset")
    sensors = load_records("sensors")
    if any(row["sensor_id"] == sensor.sensor_id for row in sensors):
        raise ValueError("Sensor ID already exists")
    if sensor.indicator not in {"vibration_rms", "temperature", "current"}:
        raise ValueError("Unsupported sensor indicator")
    sensors.append(sensor.to_dict())
    save_records("sensors", sensors)


def add_readings(readings):
    return ingest_readings(readings)


def _model_path(asset_id: str) -> Path:
    safe_id = "".join(character for character in asset_id if character.isalnum() or character in "-_")
    return DATA_DIR / "models" / f"{safe_id}.pkl"


def train_model_for_asset(asset_id: str) -> dict:
    """Train and persist an asset's Isolation Forest after the 14-day data gate."""
    windows = load_records("windows")
    failures = load_records("failures")
    model = train_asset_model(windows, failures, asset_id)
    path = _model_path(asset_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        pickle.dump(model, handle)

    metadata = {
        "version": str(uuid4())[:8],
        "asset_id": asset_id,
        "trained_on_to": max(
            row["window_end"] for row in windows if row.get("asset_id") == asset_id
        ),
        "threshold": ANOMALY_SCORE,
        "recall_at_budget": 0.0,
        "precision_test": 0.0,
        "median_lead_hours": 0.0,
        "promoted": False,
    }
    versions = load_records("model_versions")
    versions.append(metadata)
    save_records("model_versions", versions)
    return metadata


def analyse_asset(asset_id: str):
    assets = load_records("assets")
    asset = next((row for row in assets if row["asset_id"] == asset_id), None)
    if asset is None:
        raise ValueError("Asset not found")

    readings = load_records("readings")
    feature = calculate_window_features(asset_id, readings)
    model_path = _model_path(asset_id)
    if model_path.exists():
        with model_path.open("rb") as handle:
            model = pickle.load(handle)
        feature.anomaly_score = score_window(model, feature.to_dict())

    windows = load_records("windows")
    windows.append(feature.to_dict())
    save_records("windows", windows)

    alerts = load_records("alerts")
    budget_state = apply_false_alarm_budget(asset_id, alerts)
    asset_windows = [row for row in windows if row["asset_id"] == asset_id]
    candidates = detect_threshold_alerts(asset, asset_windows)
    if model_path.exists():
        candidates.extend(anomaly_alerts(
            asset_id,
            asset_windows,
            threshold=ANOMALY_SCORE + budget_state["threshold_increment"],
        ))

    for candidate in candidates:
        duplicate = any(
            row["asset_id"] == asset_id
            and row["type"] == candidate["type"]
            and row["indicator"] == candidate["indicator"]
            and row["raised_at"] == candidate["raised_at"]
            for row in alerts
        )
        if not duplicate:
            alerts.append({
                "alert_id": candidate.get("alert_id", str(uuid4())),
                "asset_id": asset_id,
                "type": candidate["type"],
                "indicator": candidate["indicator"],
                "raised_at": candidate["raised_at"],
                "status": "new",
                "work_order_id": None,
                "reviewed_by": None,
            })
    save_records("alerts", alerts)
    return feature.to_dict(), alerts


def sensor_health(now: datetime | None = None) -> list[dict]:
    """Check sensor health and persist one active alert per sensor/issue."""
    readings = load_records("readings")
    sensors = {sensor["sensor_id"]: sensor for sensor in load_records("sensors")}
    alerts = load_records("alerts")
    issues = check_sensor_health(readings, now=now)
    created = []

    for issue in issues:
        sensor = sensors.get(issue["sensor_id"])
        if sensor is None:
            continue
        duplicate = any(
            alert.get("sensor_id") == issue["sensor_id"]
            and alert.get("type") == issue["type"]
            and alert.get("status") in {"new", "confirmed"}
            for alert in alerts
        )
        if duplicate:
            continue
        record = {
            "alert_id": str(uuid4()),
            "asset_id": sensor["asset_id"],
            "sensor_id": issue["sensor_id"],
            "type": issue["type"],
            "indicator": sensor["indicator"],
            "raised_at": issue["raised_at"],
            "status": "new",
            "work_order_id": None,
            "reviewed_by": None,
        }
        alerts.append(record)
        created.append(record)

    if created:
        save_records("alerts", alerts)
    return issues


def confirm_alert(alert_id: str, technician_note: str = "") -> dict:
    alerts = load_records("alerts")
    alert = next((row for row in alerts if row["alert_id"] == alert_id), None)
    if alert is None:
        raise ValueError("Alert not found")
    if alert.get("status") != "new":
        raise ValueError("Only a new alert can be confirmed")

    assets = load_records("assets")
    asset = next((row for row in assets if row["asset_id"] == alert["asset_id"]), None)
    if asset is None:
        raise ValueError("Asset not found for alert")

    order = create_work_order(alert, asset, technician_note=technician_note)
    alert["status"] = "confirmed"
    alert["work_order_id"] = order["work_order_id"]
    save_records("alerts", alerts)

    orders = load_records("work_orders")
    orders.append(order)
    save_records("work_orders", orders)
    return order


def mark_false_alarm(alert_id: str, reviewer: str) -> dict:
    alerts = load_records("alerts")
    alert = next((row for row in alerts if row["alert_id"] == alert_id), None)
    if alert is None:
        raise ValueError("Alert not found")
    if alert.get("status") != "new":
        raise ValueError("Only new alerts can be reviewed")
    alert["status"] = "false_alarm"
    alert["reviewed_by"] = reviewer
    save_records("alerts", alerts)
    return apply_false_alarm_budget(alert["asset_id"], alerts)


def record_failure(asset_id: str, failed_at: str, failure_mode: str) -> dict:
    """Add a labelled failure event used for training exclusions and evaluation."""
    assets = load_records("assets")
    if not any(asset["asset_id"] == asset_id for asset in assets):
        raise ValueError("Asset not found")
    try:
        datetime.fromisoformat(failed_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("Failure timestamp must be ISO 8601") from exc
    failures = load_records("failures")
    event = {
        "failure_id": str(uuid4()), "asset_id": asset_id,
        "failed_at": failed_at, "failure_mode": failure_mode,
    }
    failures.append(event)
    save_records("failures", failures)
    return event


def evaluate_saved_model(test_start: datetime, test_end: datetime) -> dict:
    """Evaluate saved alert records against labelled failures for a test period."""
    return evaluate_model(
        load_records("alerts"),
        load_records("failures"),
        test_start,
        test_end,
    )
