from flask import Flask, jsonify, request
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("practice.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_app():
    app = Flask(__name__)

    @app.get("/api/v1/assets/<asset_id>/health")
    def asset_health(asset_id):
        db = get_db()
        try:
            asset = db.execute(
                "SELECT asset_id FROM asset WHERE asset_id = ?", (asset_id,)
            ).fetchone()
            if asset is None:
                return jsonify({"error": "Asset not found"}), 404

            feature = db.execute("""
                SELECT vibration_rms, vibration_peak, vibration_kurtosis,
                       temperature_mean, temperature_slope, current_mean,
                       anomaly_score
                FROM window_feature
                WHERE asset_id = ?
                ORDER BY window_end DESC
                LIMIT 1
            """, (asset_id,)).fetchone()

            open_alerts = db.execute("""
                SELECT COUNT(*) AS total
                FROM alert
                WHERE asset_id = ? AND status = 'new'
            """, (asset_id,)).fetchone()["total"]

            # Demonstration only: TDD does not prescribe this status rule.
            status = "alarm" if open_alerts > 0 else "ok"
            indicators = dict(feature) if feature else []
            return jsonify({
                "status": status,
                "indicators": indicators,
                "open_alerts": open_alerts
            }), 200
        finally:
            db.close()

    @app.get("/api/v1/alerts")
    def list_alerts():
        status = request.args.get("status")
        asset_id = request.args.get("asset_id")

        sql = "SELECT alert_id, asset_id, type, indicator, raised_at, status, work_order_id, reviewed_by FROM alert WHERE 1=1"
        params = []
        if status:
            sql += " AND status = ?"
            params.append(status)
        if asset_id:
            sql += " AND asset_id = ?"
            params.append(asset_id)
        sql += " ORDER BY raised_at DESC"

        db = get_db()
        try:
            rows = db.execute(sql, params).fetchall()
            return jsonify([dict(row) for row in rows]), 200
        finally:
            db.close()

    return app
