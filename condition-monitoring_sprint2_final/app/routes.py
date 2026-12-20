"""The 8 API endpoints (TDD section 14)."""
from flask import Blueprint, jsonify, request

from app import alerts, health, report
from app.data import PHYSICAL_RANGE, load_readings, parse_time
from app.errors import ApiError
from app.extensions import db
from app.models import Asset, Sensor
from app.rules import run_rules

api = Blueprint("api", __name__)


@api.post("/rules/run")
def rules_run():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or "from" not in body or "to" not in body:
        raise ApiError(400, "invalid_input", "Send JSON like {\"from\": \"2026-06-01T00:00:00\", \"to\": \"2026-06-30T10:00:00\"}")
    start, end = parse_time(body["from"], "from"), parse_time(body["to"], "to")
    if start > end:
        raise ApiError(422, "unprocessable", "'from' must not be after 'to'")
    created, invalid = run_rules(start, end)
    return jsonify({"alerts_created": created, "invalid_readings": invalid})


@api.get("/assets")
def assets_list():
    return jsonify(health.asset_health())


@api.get("/assets/<asset_id>/readings")
def asset_readings(asset_id):
    if db.session.get(Asset, asset_id) is None:
        raise ApiError(404, "not_found", f"Asset {asset_id} does not exist")
    indicator = request.args.get("indicator")
    if indicator not in PHYSICAL_RANGE:
        raise ApiError(400, "invalid_input", f"indicator must be one of {', '.join(PHYSICAL_RANGE)}")
    start = parse_time(request.args["from"], "from") if request.args.get("from") else None
    end = parse_time(request.args["to"], "to") if request.args.get("to") else None
    if start and end and start > end:
        raise ApiError(400, "invalid_input", "'from' must not be after 'to'")

    sensor = Sensor.query.filter_by(asset_id=asset_id, indicator=indicator).first()
    if sensor is None:
        return jsonify([])
    valid, _ = load_readings(sensor.sensor_id, indicator, start, end)
    return jsonify([{"reading_time": t.isoformat(), "value": v} for t, v in valid])


@api.get("/alerts")
def alerts_list():
    return jsonify([a.to_dict() for a in alerts.list_alerts(request.args.get("status"))])


@api.post("/alerts/<int:alert_id>/confirm")
def alert_confirm(alert_id):
    work_order = alerts.confirm_alert(alert_id)
    return jsonify({"work_order_id": work_order.work_order_id, "priority": work_order.priority,
                    "due_by": work_order.due_by.isoformat()}), 201


@api.post("/alerts/<int:alert_id>/false-alarm")
def alert_false_alarm(alert_id):
    body = request.get_json(silent=True)
    reason = body.get("reason") if isinstance(body, dict) else None
    alert = alerts.mark_false_alarm(alert_id, reason)
    return jsonify({"status": alert.status})


@api.get("/health/sensors")
def health_sensors():
    return jsonify([{"sensor_id": s["sensor_id"], "last_reading_time": s["last_reading_time"],
                     "status": s["status"]} for s in health.sensor_statuses()])


@api.get("/report/detection")
def report_detection():
    return jsonify(report.detection_summary())
