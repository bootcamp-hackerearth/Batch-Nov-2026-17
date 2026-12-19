from flask import Blueprint, jsonify, request
from app import db
from app.models import Asset

api = Blueprint("api", __name__)

@api.get("/health")
def health():
    return jsonify({"status": "ok", "service": "S2-T29 migration practice"})

@api.get("/assets")
def list_assets():
    return jsonify([asset.to_dict() for asset in Asset.query.order_by(Asset.id).all()])

@api.post("/assets")
def create_asset():
    data = request.get_json(silent=True) or {}
    asset_code = data.get("asset_code")
    name = data.get("name")
    if not asset_code or not name:
        return jsonify({"error": "asset_code and name are required"}), 400
    asset = Asset(asset_code=asset_code, name=name)
    db.session.add(asset)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not create asset; check for duplicate asset_code"}), 409
    return jsonify(asset.to_dict()), 201

@api.get("/assets/<int:asset_id>")
def get_asset(asset_id):
    asset = db.session.get(Asset, asset_id)
    if asset is None:
        return jsonify({"error": "Asset not found"}), 404
    return jsonify(asset.to_dict())
