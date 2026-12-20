"""Asset CRUD (extra feature): create, read, update and delete assets.

Safety rule
-----------
An asset that already has sensors, failure records, alerts or work orders is PROTECTED:
the provided data belongs to it, so it cannot be changed or deleted (409). A newly created
asset has none of these, so it can be edited and deleted freely. Nothing else is ever touched.
"""
import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.errors import ApiError
from app.extensions import db
from app.models import Alert, Asset, FailureRecord, Sensor, WorkOrder

crud = Blueprint("crud", __name__)

ID_PATTERN = re.compile(r"^[A-Za-z0-9-]{1,20}$")
CLASSES = ("I", "II")
CRITICALITIES = ("A", "B", "C")
EDITABLE = ("name", "asset_class", "criticality", "zone")     # asset_id can never be changed
REQUIRED = ("asset_id", "name", "asset_class", "criticality")


# ---------------- helpers ----------------
def _json_object():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ApiError(400, "invalid_input", "Send a JSON object, for example {\"name\": \"Pump\"}")
    unknown = sorted(set(body) - set(REQUIRED + ("zone",)))
    if unknown:
        raise ApiError(400, "invalid_input", f"Unknown field(s): {', '.join(unknown)}")
    return body


def _clean(field, value):
    """Check one value and return it in its stored form."""
    if field == "name":
        if not isinstance(value, str) or not value.strip():
            raise ApiError(400, "invalid_input", "name must be a non-empty text")
        if len(value.strip()) > 100:
            raise ApiError(400, "invalid_input", "name must be at most 100 characters")
        return value.strip()
    if field == "asset_class":
        if not isinstance(value, str) or value.strip().upper() not in CLASSES:
            raise ApiError(400, "invalid_input", f"asset_class must be one of {', '.join(CLASSES)}")
        return value.strip().upper()
    if field == "criticality":
        if not isinstance(value, str) or value.strip().upper() not in CRITICALITIES:
            raise ApiError(400, "invalid_input", f"criticality must be one of {', '.join(CRITICALITIES)}")
        return value.strip().upper()
    if field == "zone":
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if not isinstance(value, str) or len(value.strip()) > 20:
            raise ApiError(400, "invalid_input", "zone must be a text of at most 20 characters")
        return value.strip()
    raise ApiError(400, "invalid_input", f"Unknown field: {field}")


def _find(asset_id):
    asset = db.session.get(Asset, asset_id.strip().upper())      # ids are stored in capitals
    if asset is None:
        raise ApiError(404, "not_found", f"Asset {asset_id} does not exist")
    return asset


def _usage(asset):
    """What is attached to this asset: {label: count}, only the non-zero ones."""
    counts = {
        "sensor(s)": Sensor.query.filter_by(asset_id=asset.asset_id).count(),
        "failure record(s)": FailureRecord.query.filter_by(asset_id=asset.asset_id).count(),
        "alert(s)": Alert.query.filter_by(asset_id=asset.asset_id).count(),
        "work order(s)": WorkOrder.query.filter_by(asset_id=asset.asset_id).count(),
    }
    return {label: n for label, n in counts.items() if n}


def _require_unprotected(asset, action):
    used = _usage(asset)
    if used:
        what = ", ".join(f"{n} {label}" for label, n in used.items())
        raise ApiError(409, "conflict", f"Asset {asset.asset_id} has {what}, so it cannot be {action}. "
                                         "Only assets without any attached data can be changed or deleted.")


def _asset_json(asset):
    return {"asset_id": asset.asset_id, "name": asset.name, "asset_class": asset.asset_class,
            "criticality": asset.criticality, "zone": asset.zone, "protected": bool(_usage(asset))}


# ---------------- endpoints ----------------
@crud.post("/assets")
def create_asset():
    body = _json_object()
    missing = [f for f in REQUIRED if f not in body]
    if missing:
        raise ApiError(400, "invalid_input", f"Missing field(s): {', '.join(missing)}")

    raw_id = body["asset_id"]
    asset_id = raw_id.strip().upper() if isinstance(raw_id, str) else ""
    if not ID_PATTERN.match(asset_id):
        raise ApiError(400, "invalid_input", "asset_id must be 1 to 20 letters, digits or dashes, for example A-900")
    values = {f: _clean(f, body[f]) for f in EDITABLE if f in body}

    if db.session.get(Asset, asset_id) is not None:
        raise ApiError(409, "conflict", f"Asset {asset_id} already exists")
    asset = Asset(asset_id=asset_id, name=values["name"], asset_class=values["asset_class"],
                  criticality=values["criticality"], zone=values.get("zone"))
    db.session.add(asset)
    try:
        db.session.commit()
    except IntegrityError:                         # someone created the same id at the same moment
        db.session.rollback()
        raise ApiError(409, "conflict", f"Asset {asset_id} already exists")
    return jsonify(_asset_json(asset)), 201


@crud.get("/assets/<asset_id>")
def read_asset(asset_id):
    return jsonify(_asset_json(_find(asset_id)))


@crud.patch("/assets/<asset_id>")
def update_asset(asset_id):
    asset = _find(asset_id)
    body = _json_object()
    if "asset_id" in body and (not isinstance(body["asset_id"], str)
                               or body["asset_id"].strip().upper() != asset.asset_id):
        raise ApiError(400, "invalid_input", "asset_id cannot be changed")
    changes = {f: _clean(f, body[f]) for f in EDITABLE if f in body}
    if not changes:
        raise ApiError(400, "invalid_input", f"Send at least one of: {', '.join(EDITABLE)}")

    _require_unprotected(asset, "changed")
    for field, value in changes.items():
        setattr(asset, field, value)
    db.session.commit()
    return jsonify(_asset_json(asset))


@crud.delete("/assets/<asset_id>")
def delete_asset(asset_id):
    asset = _find(asset_id)
    _require_unprotected(asset, "deleted")
    db.session.delete(asset)
    db.session.commit()
    return "", 204
