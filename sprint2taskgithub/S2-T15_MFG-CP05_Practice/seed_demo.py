import sqlite3
from pathlib import Path

db_path = Path(__file__).with_name("practice.db")
conn = sqlite3.connect(db_path)
conn.executescript("""
CREATE TABLE IF NOT EXISTS asset (
    asset_id TEXT PRIMARY KEY,
    name TEXT,
    class TEXT,
    criticality TEXT,
    installed_on TEXT
);
CREATE TABLE IF NOT EXISTS window_feature (
    asset_id TEXT,
    window_end TEXT,
    vibration_rms REAL,
    vibration_peak REAL,
    vibration_kurtosis REAL,
    temperature_mean REAL,
    temperature_slope REAL,
    current_mean REAL,
    anomaly_score REAL
);
CREATE TABLE IF NOT EXISTS alert (
    alert_id TEXT PRIMARY KEY,
    asset_id TEXT,
    type TEXT,
    indicator TEXT,
    raised_at TEXT,
    status TEXT,
    work_order_id TEXT,
    reviewed_by TEXT
);
""")
conn.execute("INSERT OR IGNORE INTO asset VALUES (?, ?, ?, ?, ?)",
             ("M-101", "Main Conveyor Motor", "II", "A", "2025-01-10"))
conn.execute("""INSERT INTO window_feature
(asset_id, window_end, vibration_rms, vibration_peak, vibration_kurtosis,
 temperature_mean, temperature_slope, current_mean, anomaly_score)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
             ("M-101", "2026-12-13T10:00:00Z", 5.2, 7.1, 2.4, 68.5, 0.2, 12.4, 0.35))
conn.execute("""INSERT OR IGNORE INTO alert
(alert_id, asset_id, type, indicator, raised_at, status, work_order_id, reviewed_by)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
             ("ALT-DEMO-001", "M-101", "threshold", "vibration_rms",
              "2026-12-13T09:50:00Z", "new", None, None))
conn.commit()
conn.close()
print("Practice database seeded: practice.db")
