from datetime import datetime

from flask import Blueprint, abort, current_app, jsonify, request
from werkzeug.exceptions import HTTPException
from sqlalchemy import select

from . import alerts, health, report, rules
from .data import RANGES, read_readings
from .models import Alert, Asset

bp = Blueprint("main", __name__)


def db():
    return current_app.db


def as_of():
    return current_app.config["AS_OF_TIME"]


def settings():
    return current_app.config["SETTINGS"]


def json_object():
    """The JSON request body as a dict: {} when there is no body, 422 for anything but an object."""
    if not request.get_data(cache=True).strip():
        return {}
    body = request.get_json(silent=True, force=True)
    if not isinstance(body, dict):
        abort(422, "request body must be a JSON object")
    return body


def row(obj):
    # open_key is a database helper column, not part of the alert.
    values = {c.name: getattr(obj, c.name) for c in obj.__table__.columns if c.name != "open_key"}
    return {k: v.isoformat(" ") if isinstance(v, datetime) else v for k, v in values.items()}


def period(source):
    try:
        start, end = (datetime.fromisoformat(source[k]) if source.get(k) else None for k in ("from", "to"))
    except (ValueError, TypeError):
        abort(422, "from and to must be ISO times without a time zone")
    if any(t is not None and t.tzinfo is not None for t in (start, end)):
        # Stored times are naive UTC, so an offset or "Z" cannot be compared with them safely.
        abort(422, "from and to must be ISO times without a time zone")
    if start and end and start > end:
        abort(422, "from is after to")
    return start, end


@bp.app_errorhandler(HTTPException)
def http_error(error):
    return jsonify(error=error.description), error.code


@bp.errorhandler(alerts.AlertError)
def alert_error(error):
    return jsonify(error=str(error)), error.code


@bp.post("/api/rules/run")
def run():
    return jsonify(rules.run_rules(db(), *period(json_object()), settings=settings()))


@bp.get("/api/assets")
def assets():
    return jsonify([{"asset_id": a["asset_id"], "health": a["health"]}
                    for a in health.asset_health(db(), as_of(), settings())])


@bp.get("/api/assets/<asset_id>/readings")
def readings(asset_id):
    if not db().get(Asset, asset_id):
        abort(404, "unknown asset")
    indicator = request.args.get("indicator")
    if indicator not in RANGES:
        abort(422, "unknown indicator")
    valid, _ = read_readings(db(), asset_id, indicator, *period(request.args))
    return jsonify([{"reading_time": t.isoformat(" "), "value": v} for t, v in valid])


@bp.get("/api/alerts")
def list_alerts():
    status = request.args.get("status")
    if status and status not in ("open", "confirmed", "false_alarm"):
        abort(400, "unknown status")
    query = select(Alert).order_by(Alert.raised_at)
    if status:
        query = query.where(Alert.status == status)
    return jsonify([row(a) for a in db().scalars(query)])


@bp.post("/api/alerts/<int:alert_id>/confirm")
def confirm(alert_id):
    order = alerts.confirm(db(), alert_id)
    return jsonify(work_order_id=order.work_order_id, priority=order.priority,
                   due_by=order.due_by.isoformat(" ")), 201


@bp.post("/api/alerts/<int:alert_id>/false-alarm")
def false_alarm(alert_id):
    alerts.false_alarm(db(), alert_id, json_object().get("reason"))
    return jsonify(status="false_alarm")


@bp.get("/api/health/sensors")
def sensors():
    return jsonify([{"sensor_id": s["sensor_id"], "status": s["status"],
                     "last_reading_time": s["last_reading_time"] and s["last_reading_time"].isoformat(" ")}
                    for s in health.sensor_health(db(), as_of(), settings())])


@bp.get("/api/report/detection")
def detection():
    return jsonify(report.detection_summary(db(), settings()))
