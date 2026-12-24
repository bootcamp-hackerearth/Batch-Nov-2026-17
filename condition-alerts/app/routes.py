"""HTTP endpoints grouped by resource, with a common /api prefix."""

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

from flask import (
    Blueprint,
    Flask,
    Response,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import select

from .alerts import confirm, reject
from .data import read_rows
from .errors import APIError
from .health import assets_health, sensors_health
from .logic import RANGES
from .models import Alert, Asset, db
from .report import detection_summary
from .rules import run_rules

rules_api = Blueprint("rules", __name__, url_prefix="/api")
assets_api = Blueprint("assets", __name__, url_prefix="/api")
alerts_api = Blueprint("alerts", __name__, url_prefix="/api")
health_api = Blueprint("health", __name__, url_prefix="/api")
report_api = Blueprint("report", __name__, url_prefix="/api")
pages = Blueprint("pages", __name__)


def register_blueprints(app: Flask) -> None:
    blueprints = (rules_api, assets_api, alerts_api, health_api, report_api, pages)
    for blueprint in blueprints:
        app.register_blueprint(blueprint)


def parse_time(value: object, field: str) -> datetime:
    """Accept an ISO datetime and normalize it to naive UTC."""
    try:
        if not isinstance(value, str) or "T" not in value and " " not in value:
            raise ValueError
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return t.astimezone(timezone.utc).replace(tzinfo=None) if t.tzinfo else t
    except (ValueError, OverflowError):
        raise APIError(400, "Expected ISO datetime", field)


def window(values: Mapping[str, Any]) -> tuple[datetime, datetime]:
    start, end = (parse_time(values.get(k), k) for k in ("from", "to"))
    if start > end:
        raise APIError(422, "from must not be after to", "from")
    return start, end


def body() -> dict[str, Any]:
    value = request.get_json(silent=True)
    if not isinstance(value, dict):
        raise APIError(400, "Expected JSON object")
    return value


def serial(value: Any) -> Any:
    """Keep the same UTC timestamp format for all JSON responses."""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, dict):
        return {k: serial(v) for k, v in value.items()}
    if isinstance(value, list):
        return [serial(v) for v in value]
    return value


@rules_api.post("/rules/run")
def rules_run() -> dict[str, int]:
    return run_rules(*window(body()))


@assets_api.get("/assets")
def assets() -> Response:
    return jsonify(
        assets_health(
            current_app.config["AS_OF_TIME"],
            current_app.config["RULE_SETTINGS"].silent_minutes,
        )
    )


@assets_api.get("/assets/<asset_id>/readings")
def readings(asset_id: str) -> Response:
    if db.session.get(Asset, asset_id) is None:
        raise APIError(404, "Unknown asset")
    indicator = request.args.get("indicator")
    if indicator not in RANGES:
        raise APIError(400, "Unknown indicator", "indicator")
    rows, _ = read_rows(asset_id, indicator, *window(request.args))
    return jsonify([{"reading_time": serial(t), "value": float(v)} for t, v in rows])


@alerts_api.get("/alerts")
def alerts() -> Response:
    status = request.args.get("status", "open")
    if status not in ("open", "confirmed", "false_alarm"):
        raise APIError(400, "Unknown status", "status")
    rows = db.session.scalars(
        select(Alert)
        .where(Alert.status == status)
        .order_by(Alert.raised_at, Alert.alert_id)
    )
    return jsonify(
        [
            serial({c.name: getattr(a, c.name) for c in Alert.__table__.columns})
            for a in rows
        ]
    )


@alerts_api.post("/alerts/<int:alert_id>/confirm")
def confirm_alert(alert_id: int) -> tuple[dict[str, Any], int]:
    return serial(confirm(alert_id)), 201


@alerts_api.post("/alerts/<int:alert_id>/false-alarm")
def false_alarm(alert_id: int) -> dict[str, str]:
    reason = body().get("reason")
    if not isinstance(reason, str) or not reason.strip() or len(reason.strip()) > 200:
        raise APIError(422, "Reason must contain 1 to 200 characters", "reason")
    return reject(alert_id, reason.strip())


@health_api.get("/health/sensors")
def health() -> Response:
    rows = sensors_health(
        current_app.config["AS_OF_TIME"],
        current_app.config["RULE_SETTINGS"].silent_minutes,
    )
    return jsonify(
        serial([{k: v for k, v in row.items() if k != "asset_id"} for row in rows])
    )


@report_api.get("/report/detection")
def report() -> dict[str, int | float]:
    return detection_summary(current_app.config["RULE_SETTINGS"].detection_window_days)


# Sprint 3 pages share one Jinja2 layout; records are loaded by fetch().
@pages.get("/")
def dashboard_page() -> Response:
    """Home page."""
    return redirect(url_for("pages.assets_page"))


@pages.get("/assets")
def assets_page() -> str:
    """Asset list page."""
    return render_template("assets.html")


@pages.get("/alerts")
def alerts_page() -> str:
    """Alert review page."""
    return render_template("alerts.html")


@pages.get("/work-orders")
def work_orders_page() -> str:
    """Work order list page."""
    return render_template("work_orders.html")


@pages.get("/sensor-health")
def sensor_health_page() -> str:
    """Sensor health page."""
    return render_template("sensor_health.html")


@pages.get("/detection")
def detection_page() -> str:
    """Detection summary page."""
    return render_template("detection.html")
