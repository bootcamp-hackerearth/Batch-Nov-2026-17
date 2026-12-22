from pathlib import Path
import sqlite3
from flask import Flask, jsonify

DB_PATH = Path(__file__).resolve().parent / "data" / "practice.db"
app = Flask(__name__)

@app.get("/api/v1/models/<version>/metrics")
def model_metrics(version):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute(
            "SELECT version, recall_at_budget, precision_test, median_lead_hours FROM model_metrics WHERE version = ?",
            (version,)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        return jsonify({"error": "model version not found"}), 404
    return jsonify({
        "version": row["version"],
        "recall_at_budget": row["recall_at_budget"],
        "precision_test": row["precision_test"],
        "median_lead_hours": row["median_lead_hours"]
    }), 200

@app.get("/")
def home():
    return jsonify({"message": "S2-T24 practice API is running"}), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
