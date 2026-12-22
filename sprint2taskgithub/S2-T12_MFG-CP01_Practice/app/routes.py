from flask import Blueprint, jsonify, request
from . import db
from .models import Item

items_bp = Blueprint("items", __name__)
ALLOWED_LOT_SIZE_RULES = {"LOT_FOR_LOT", "FIXED", "PERIOD"}

@items_bp.post("/api/v1/items")
def create_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    errors = validate(data, require_all=True)
    if errors:
        return jsonify({"errors": errors}), 422
    item = Item(name=data["name"].strip(),
                lot_size_rule=data["lot_size_rule"],
                lead_time=data["lead_time"])
    db.session.add(item)
    db.session.commit()
    return jsonify(item_json(item)), 201

@items_bp.put("/api/v1/items/<int:item_id>")
def update_item(item_id):
    item = db.session.get(Item, item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Request body must be a non-empty JSON object"}), 400
    errors = validate(data, require_all=False)
    if errors:
        return jsonify({"errors": errors}), 422
    if "name" in data:
        item.name = data["name"].strip()
    if "lot_size_rule" in data:
        item.lot_size_rule = data["lot_size_rule"]
    if "lead_time" in data:
        item.lead_time = data["lead_time"]
    db.session.commit()
    return jsonify(item_json(item)), 200

def validate(data, require_all):
    errors = {}
    if require_all:
        for field in ("name", "lot_size_rule", "lead_time"):
            if field not in data:
                errors[field] = "This field is required."
    if "name" in data and (not isinstance(data["name"], str) or not data["name"].strip()):
        errors["name"] = "Must be a non-empty string."
    if "lot_size_rule" in data and data["lot_size_rule"] not in ALLOWED_LOT_SIZE_RULES:
        errors["lot_size_rule"] = "Must be one of: " + ", ".join(sorted(ALLOWED_LOT_SIZE_RULES))
    if "lead_time" in data:
        value = data["lead_time"]
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 365:
            errors["lead_time"] = "Must be an integer from 0 to 365 days."
    return errors

def item_json(item):
    return {
        "item_id": item.item_id,
        "name": item.name,
        "lot_size_rule": item.lot_size_rule,
        "lead_time": item.lead_time
    }
