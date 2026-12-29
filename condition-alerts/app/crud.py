"""Supplemental demo-data CRUD; official reference data is read-only."""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import uuid4

from flask import Blueprint, Response, jsonify, request
from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError

from .errors import APIError
from .logic import valid
from .models import Alert, Asset, FailureRecord, Sensor, SensorReading, WorkOrder, db
from .routes import body, parse_time, serial

crud_api = Blueprint("demo_crud", __name__, url_prefix="/api")
DEMO_ID = re.compile(r"DEMO-[A-Z0-9-]{1,15}")
UNITS = {"vibration_rms": "mm/s", "temperature": "deg C", "current": "A"}
MAX_BATCH = 500


def _fields(data: dict[str, Any], allowed: set[str]) -> None:
    """Reject accidental identifier edits and unsupported fields."""
    extra = set(data) - allowed
    if extra:
        raise APIError(400, "Unsupported field", min(extra))


def _text(value: object, field: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise APIError(422, f"Expected 1 to {limit} characters", field)
    return value.strip()


def _choice(value: object, field: str, options: tuple[str, ...]) -> str:
    if not isinstance(value, str) or value not in options:
        raise APIError(422, f"Expected one of: {', '.join(options)}", field)
    return value


def _demo_id(value: object, field: str) -> str:
    if value is None:
        return "DEMO-" + uuid4().hex[:15].upper()
    if not isinstance(value, str) or not DEMO_ID.fullmatch(value):
        raise APIError(422, "Use a DEMO- identifier of up to 20 characters", field)
    return value


def _get(model: Any, identifier: str | int) -> Any:
    obj = db.session.get(model, identifier)
    if obj is None:
        raise APIError(404, "Unknown " + model.__tablename__)
    return obj


def _asset_lock(asset_id: str) -> Asset:
    """Only the reserved demo namespace is writable; lock the parent first."""
    asset = db.session.scalar(
        select(Asset)
        .where(Asset.asset_id == asset_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if asset is None:
        raise APIError(404, "Unknown asset")
    # Check the stored ID, not the URL's spelling (MySQL may ignore case).
    if not DEMO_ID.fullmatch(asset.asset_id):
        raise APIError(403, "Original assets are read-only", "asset_id")
    return asset


def _sensor_lock(sensor_id: str) -> Sensor:
    original = _get(Sensor, sensor_id)
    asset = _asset_lock(original.asset_id)
    sensor = db.session.scalar(
        select(Sensor)
        .where(Sensor.sensor_id == sensor_id, Sensor.asset_id == asset.asset_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if sensor is None:
        raise APIError(404, "Unknown sensor")
    return sensor


def _reading_lock(reading_id: int) -> tuple[SensorReading, Sensor]:
    original = _get(SensorReading, reading_id)
    sensor = _sensor_lock(original.sensor_id)
    reading = db.session.scalar(
        select(SensorReading)
        .where(
            SensorReading.reading_id == reading_id,
            SensorReading.sensor_id == sensor.sensor_id,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if reading is None:
        raise APIError(404, "Unknown reading")
    return reading, sensor


def _no_history(asset_id: str, indicator: str | None = None) -> None:
    """Do not rewrite the readings underlying an existing demo alert."""
    stmt = select(Alert.alert_id).where(Alert.asset_id == asset_id)
    if indicator is not None:
        stmt = stmt.where(Alert.indicator == indicator)
    if db.session.scalar(stmt.limit(1).with_for_update()) is not None:
        raise APIError(409, "Alert history exists; delete the demo asset to reset it")


def _commit() -> None:
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise APIError(409, "Duplicate identifier, timestamp or dependent records")


def _payload(obj: Any) -> dict[str, Any]:
    result = serial({c.name: getattr(obj, c.name) for c in obj.__table__.columns})
    if isinstance(obj, SensorReading) and obj.value is not None:
        result["value"] = float(obj.value)
    return result


def _asset_values(data: dict[str, Any], create: bool) -> dict[str, Any]:
    _fields(
        data,
        (
            {"asset_id", "name", "asset_class", "criticality", "zone"}
            if create
            else {"name", "asset_class", "criticality", "zone"}
        ),
    )
    values: dict[str, Any] = {}
    if create or "name" in data:
        values["name"] = _text(data.get("name"), "name", 100)
    if create or "asset_class" in data:
        values["asset_class"] = _choice(
            data.get("asset_class"), "asset_class", ("I", "II")
        )
    if create or "criticality" in data:
        values["criticality"] = _choice(
            data.get("criticality"), "criticality", ("A", "B", "C")
        )
    if "zone" in data:
        values["zone"] = (
            None if data["zone"] is None else _text(data["zone"], "zone", 20)
        )
    if not create and not values:
        raise APIError(400, "Provide at least one field to update")
    return values


@crud_api.post("/assets")
def create_asset() -> tuple[dict[str, Any], int]:
    data = body()
    asset = Asset(
        asset_id=_demo_id(data.get("asset_id"), "asset_id"), **_asset_values(data, True)
    )
    db.session.add(asset)
    _commit()
    return _payload(asset), 201


@crud_api.get("/assets/<asset_id>")
def get_asset(asset_id: str) -> dict[str, Any]:
    return _payload(_get(Asset, asset_id))


@crud_api.put("/assets/<asset_id>")
def update_asset(asset_id: str) -> dict[str, Any]:
    asset = _asset_lock(asset_id)
    values = _asset_values(body(), False)
    if {"asset_class", "criticality"} & values.keys():
        _no_history(asset.asset_id)
    for key, value in values.items():
        setattr(asset, key, value)
    _commit()
    return _payload(asset)


@crud_api.delete("/assets/<asset_id>")
def delete_asset(asset_id: str) -> dict[str, Any]:
    """Delete only this demo asset and its simulated maintenance history."""
    asset = _asset_lock(asset_id)
    aid = asset.asset_id
    if (
        db.session.scalar(
            select(FailureRecord.failure_id)
            .where(FailureRecord.asset_id == aid)
            .limit(1)
            .with_for_update()
        )
        is not None
    ):
        raise APIError(409, "Asset has recorded failures; cleanup is blocked")
    sensors = select(Sensor.sensor_id).where(Sensor.asset_id == aid)
    alerts = select(Alert.alert_id).where(Alert.asset_id == aid)
    # Break the alert/work_order circular FK before deleting either side.
    db.session.execute(
        update(Alert).where(Alert.asset_id == aid).values(work_order_id=None)
    )
    orders = db.session.execute(
        delete(WorkOrder).where(
            WorkOrder.asset_id == aid, WorkOrder.alert_id.in_(alerts)
        )
    ).rowcount
    alert_count = db.session.execute(
        delete(Alert).where(Alert.asset_id == aid)
    ).rowcount
    reading_count = db.session.execute(
        delete(SensorReading).where(SensorReading.sensor_id.in_(sensors))
    ).rowcount
    sensor_count = db.session.execute(
        delete(Sensor).where(Sensor.asset_id == aid)
    ).rowcount
    db.session.delete(asset)
    _commit()
    return {
        "asset_id": aid,
        "deleted": {
            "assets": 1,
            "sensors": sensor_count,
            "readings": reading_count,
            "alerts": alert_count,
            "work_orders": orders,
        },
    }


def _sensor_values(
    data: dict[str, Any], indicator: str | None = None
) -> tuple[str, str]:
    kind = _choice(data.get("indicator", indicator), "indicator", tuple(UNITS))
    unit = _choice(data.get("unit", UNITS[kind]), "unit", (UNITS[kind],))
    return kind, unit


def _unique_sensor(asset_id: str, indicator: str, exclude: str | None = None) -> None:
    stmt = select(Sensor.sensor_id).where(
        Sensor.asset_id == asset_id, Sensor.indicator == indicator
    )
    if exclude is not None:
        stmt = stmt.where(Sensor.sensor_id != exclude)
    if db.session.scalar(stmt.limit(1).with_for_update()) is not None:
        raise APIError(409, "Only one sensor per indicator is supported", "indicator")


@crud_api.post("/sensors")
def create_sensor() -> tuple[dict[str, Any], int]:
    data = body()
    _fields(data, {"asset_id", "sensor_id", "indicator", "unit"})
    asset = _asset_lock(_text(data.get("asset_id"), "asset_id", 20))
    indicator, unit = _sensor_values(data)
    _no_history(asset.asset_id, indicator)
    _unique_sensor(asset.asset_id, indicator)
    sensor = Sensor(
        sensor_id=_demo_id(data.get("sensor_id"), "sensor_id"),
        asset_id=asset.asset_id,
        indicator=indicator,
        unit=unit,
    )
    db.session.add(sensor)
    _commit()
    return _payload(sensor), 201


@crud_api.get("/sensors")
def list_sensors() -> Response:
    stmt = select(Sensor).order_by(Sensor.asset_id, Sensor.indicator, Sensor.sensor_id)
    aid = request.args.get("asset_id")
    if aid is not None:
        asset = _get(Asset, aid)
        stmt = stmt.where(Sensor.asset_id == asset.asset_id)
    return jsonify([_payload(s) for s in db.session.scalars(stmt)])


@crud_api.get("/sensors/<sensor_id>")
def get_sensor(sensor_id: str) -> dict[str, Any]:
    return _payload(_get(Sensor, sensor_id))


@crud_api.put("/sensors/<sensor_id>")
def update_sensor(sensor_id: str) -> dict[str, Any]:
    sensor = _sensor_lock(sensor_id)
    data = body()
    _fields(data, {"indicator", "unit"})
    if not data:
        raise APIError(400, "Provide an indicator or unit")
    indicator, unit = _sensor_values(data, sensor.indicator)
    if indicator != sensor.indicator:
        _no_history(sensor.asset_id, sensor.indicator)
        _no_history(sensor.asset_id, indicator)
        if (
            db.session.scalar(
                select(SensorReading.reading_id)
                .where(SensorReading.sensor_id == sensor.sensor_id)
                .limit(1)
                .with_for_update()
            )
            is not None
        ):
            raise APIError(409, "Delete the sensor readings before changing indicator")
        _unique_sensor(sensor.asset_id, indicator, sensor.sensor_id)
    sensor.indicator, sensor.unit = indicator, unit
    _commit()
    return _payload(sensor)


@crud_api.delete("/sensors/<sensor_id>")
def delete_sensor(sensor_id: str) -> dict[str, Any]:
    sensor = _sensor_lock(sensor_id)
    sid = sensor.sensor_id
    _no_history(sensor.asset_id, sensor.indicator)
    count = db.session.execute(
        delete(SensorReading).where(SensorReading.sensor_id == sid)
    ).rowcount
    db.session.delete(sensor)
    _commit()
    return {"sensor_id": sid, "deleted": {"sensors": 1, "readings": count}}


def _time(value: object) -> datetime:
    stamp = parse_time(value, "reading_time")
    if stamp.minute % 10 or stamp.second or stamp.microsecond:
        raise APIError(422, "Use a UTC 10-minute sampling timestamp", "reading_time")
    return stamp


def _value(indicator: str, value: object) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise APIError(422, "Expected a numeric reading", "value")
    try:
        number = Decimal(str(value))
        if not valid(indicator, number) or number != number.quantize(Decimal("0.001")):
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise APIError(
            422, "Reading outside physical range or exceeds 3 decimals", "value"
        )
    return number


def _reading_values(data: dict[str, Any], indicator: str) -> tuple[datetime, Decimal]:
    _fields(data, {"reading_time", "value"})
    return _time(data.get("reading_time")), _value(indicator, data.get("value"))


@crud_api.post("/readings")
def create_readings() -> tuple[dict[str, Any], int]:
    """Store a single reading or one bounded atomic batch; never run rules."""
    data = body()
    sensor = _sensor_lock(_text(data.get("sensor_id"), "sensor_id", 20))
    _no_history(sensor.asset_id, sensor.indicator)
    batch = "readings" in data
    _fields(
        data,
        {"sensor_id", "readings"} if batch else {"sensor_id", "reading_time", "value"},
    )
    items = (
        data.get("readings")
        if batch
        else [{k: v for k, v in data.items() if k != "sensor_id"}]
    )
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_BATCH:
        raise APIError(422, f"Provide 1 to {MAX_BATCH} readings", "readings")
    if not all(isinstance(item, dict) for item in items):
        raise APIError(400, "Each reading must be a JSON object", "readings")
    values = [_reading_values(item, sensor.indicator) for item in items]
    if len({stamp for stamp, _ in values}) != len(values):
        raise APIError(409, "Duplicate timestamp within batch", "reading_time")
    rows = [
        SensorReading(sensor_id=sensor.sensor_id, reading_time=stamp, value=value)
        for stamp, value in values
    ]
    db.session.add_all(rows)
    _commit()
    if batch:
        return {
            "created": len(rows),
            "reading_ids": [row.reading_id for row in rows],
        }, 201
    return _payload(rows[0]), 201


@crud_api.get("/readings")
def list_readings() -> Response:
    sid = request.args.get("sensor_id")
    if not sid:
        raise APIError(400, "sensor_id is required", "sensor_id")
    sensor = _get(Sensor, sid)
    stmt = select(SensorReading).where(SensorReading.sensor_id == sensor.sensor_id)
    return jsonify(
        [
            _payload(row)
            for row in db.session.scalars(stmt.order_by(SensorReading.reading_time))
        ]
    )


@crud_api.get("/readings/<int:reading_id>")
def get_reading(reading_id: int) -> dict[str, Any]:
    return _payload(_get(SensorReading, reading_id))


@crud_api.put("/readings/<int:reading_id>")
def update_reading(reading_id: int) -> dict[str, Any]:
    row, sensor = _reading_lock(reading_id)
    _no_history(sensor.asset_id, sensor.indicator)
    data = body()
    _fields(data, {"reading_time", "value"})
    if not data:
        raise APIError(400, "Provide a reading_time or value")
    if "reading_time" in data:
        row.reading_time = _time(data["reading_time"])
    if "value" in data:
        row.value = _value(sensor.indicator, data["value"])
    _commit()
    return _payload(row)


@crud_api.delete("/readings/<int:reading_id>")
def delete_reading(reading_id: int) -> tuple[str, int]:
    row, sensor = _reading_lock(reading_id)
    _no_history(sensor.asset_id, sensor.indicator)
    db.session.delete(row)
    _commit()
    return "", 204
