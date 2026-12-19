from pathlib import Path
import sqlite3

data_dir = Path(__file__).resolve().parent / "data"
data_dir.mkdir(exist_ok=True)
db_path = data_dir / "practice.db"
if db_path.exists():
    db_path.unlink()
conn = sqlite3.connect(db_path)
conn.execute("""
CREATE TABLE model_metrics (
    version TEXT PRIMARY KEY,
    recall_at_budget REAL NOT NULL,
    precision_test REAL NOT NULL,
    median_lead_hours REAL NOT NULL
)
""")
conn.execute("""
INSERT INTO model_metrics VALUES ('MODEL-001', 0.80, 0.90, 12.5)
""")
conn.commit()
conn.close()
print("Practice database initialized with MODEL-001 metrics.")
