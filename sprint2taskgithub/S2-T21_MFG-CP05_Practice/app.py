from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import uuid

from flask import Flask, jsonify, request

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "practice.db"

app = Flask(__name__)


def get_db():
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def parse_datetime(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed
    except ValueError:
        return None


@app.post("/api/v1/failures")
def record_failure():
    payload = request.get_json(silent=True) or {}
    asset_id = payload.get("asset_id")
    failed_at_text = payload.get("failed_at")
    failure_mode = payload.get("failure_mode")

    failed_at = parse_datetime(failed_at_text)
    if not asset_id or not failure_mode or failed_at is None:
        return jsonify({"error": "asset_id, valid failed_at and failure_mode are required"}), 400

    if failed_at > datetime.now(timezone.utc):
        return jsonify({"error": "failed_at cannot be in the future"}), 422

    failure_id = str(uuid.uuid4())
    conn = get_db()
    try:
        asset = conn.execute(
            "SELECT asset_id FROM assets WHERE asset_id = ?", (asset_id,)
        ).fetchone()
        if asset is None:
            return jsonify({"error": "asset not found"}), 404

        conn.execute(
            """INSERT INTO failure_events
               (failure_id, asset_id, failed_at, failure_mode)
               VALUES (?, ?, ?, ?)""",
            (failure_id, asset_id, failed_at.isoformat(), failure_mode),
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({"failure_id": failure_id}), 201


@app.post("/api/v1/models/train")
def train_model():
    payload = request.get_json(silent=True) or {}
    train_to = parse_datetime(payload.get("train_to"))
    test_from = parse_datetime(payload.get("test_from"))

    if train_to is None or test_from is None:
        return jsonify({"error": "valid train_to and test_from are required"}), 400

    conn = get_db()
    try:
        state = conn.execute(
            "SELECT status FROM training_state WHERE id = 1"
        ).fetchone()
        if state and state["status"] == "running":
            return jsonify({"error": "model training is already running"}), 409

        version = "F04-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        conn.execute(
            """INSERT INTO model_versions
               (version, train_to, test_from, status)
               VALUES (?, ?, ?, 'running')""",
            (version, train_to.isoformat(), test_from.isoformat()),
        )
        conn.execute(
            """INSERT INTO training_state (id, status, version)
               VALUES (1, 'running', ?)
               ON CONFLICT(id) DO UPDATE SET status='running', version=excluded.version""",
            (version,),
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({"version": version}), 202


@app.get("/api/v1/failures")
def list_failures():
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT failure_id, asset_id, failed_at, failure_mode FROM failure_events ORDER BY failed_at"
        ).fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        conn.close()


@app.get("/")
def home():
    return jsonify({"message": "S2-T21 MFG-CP-05 practice API is running"}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
