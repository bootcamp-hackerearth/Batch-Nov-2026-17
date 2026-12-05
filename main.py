"""Sprint 1 demo: simulate -> ingest -> features -> alerts -> work order -> evaluation.

Run from the condition-monitoring folder:   python main.py
"""
from datetime import datetime, timedelta, timezone

from data.simulator import simulate_readings
from ingest.readings import ReadingStore
from models.entities import Asset, FailureEvent, Sensor
from models.report import evaluate_detector
from pipeline import run_pipeline
from workorders.create import confirm_alert

IST = timezone(timedelta(hours=5, minutes=30))


def main():
    asset = Asset("A001", "hydraulic pump", "II", "A", "2025-01-15")
    sensors = [
        Sensor("S001", "A001", "vibration_rms", "mm/s"),
        Sensor("S002", "A001", "temperature", "C"),
        Sensor("S003", "A001", "current", "A"),
    ]
    start = datetime(2026, 12, 3, 6, 0, tzinfo=IST)

    store = ReadingStore()
    for reading in simulate_readings(sensors, start, minutes=240, degrade_after_minutes=90):
        store.add(reading)

    now = start + timedelta(minutes=240)
    result = run_pipeline(asset, sensors, store, now)

    print(f"Readings stored : {store.count()}")
    print(f"Window features : {len(result['features'])}")
    print(f"Anomaly threshold in force: {result['anomaly_threshold']}")
    print("\nALERTS")
    for alert in result["alerts"]:
        print(f"  {alert.raised_at}  {alert.type:<13} {alert.indicator}")

    if not result["alerts"]:
        return

    first = result["alerts"][0]
    work_order = confirm_alert(first, asset, "engineer1", now)
    print(f"\nWORK ORDER {work_order.work_order_id}  due {work_order.due_at}")
    print(f"  check: {work_order.recommended_check}")

    failure = FailureEvent("F001", "A001", (now + timedelta(hours=30)).isoformat(), "bearing")
    baseline = [a for a in result["alerts"] if a.type == "threshold"]
    report = evaluate_detector(result["alerts"], baseline, [failure], {"A001": asset})
    print("\nEVALUATION (detector vs threshold-only baseline)")
    for name in ("detector", "baseline"):
        print(f"  {name:<8} precision/recall: {report[name]['precision']:.2f} / "
              f"{report[name]['recall']:.2f}")
    print(f"  median lead time (h) by class: {report['median_lead_hours']}")


if __name__ == "__main__":
    main()
