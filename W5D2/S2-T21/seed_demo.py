from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "practice.db"

DATA_DIR.mkdir(exist_ok=True)
if DB_PATH.exists():
    DB_PATH.unlink()

conn = sqlite3.connect(DB_PATH)
conn.execute("""
CREATE TABLE assets (
    asset_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
)
""")
conn.execute("""
CREATE TABLE failure_events (
    failure_id TEXT PRIMARY KEY,
    asset_id TEXT NOT NULL,
    failed_at TEXT NOT NULL,
    failure_mode TEXT NOT NULL,
    FOREIGN KEY (asset_id) REFERENCES assets(asset_id)
)
""")
conn.execute("""
CREATE TABLE model_versions (
    version TEXT PRIMARY KEY,
    train_to TEXT NOT NULL,
    test_from TEXT NOT NULL,
    status TEXT NOT NULL
)
""")
conn.execute("""
CREATE TABLE training_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    status TEXT NOT NULL,
    version TEXT
)
""")
conn.executemany(
    "INSERT INTO assets (asset_id, name) VALUES (?, ?)",
    [
        ("M-101", "Main Conveyor Motor"),
        ("M-102", "Cooling Pump"),
        ("M-103", "Packing Line Motor"),
    ],
)
conn.commit()
conn.close()
print("Practice database initialized with assets M-101, M-102 and M-103.")
