from pathlib import Path
import hashlib

root = Path(__file__).resolve().parents[1]
raw = (root / "sql/dataset.sql").read_bytes()
assert (
    hashlib.sha256(raw).hexdigest()
    == "b6f2abd8c27eae0ec81dae1c9b7b8e98df9225c38427b7e9ae2262addecad74d"
)
text = raw.decode()
for old, new in (
    (
        "DROP DATABASE IF EXISTS condition_db;",
        "-- No database is dropped by this test copy.",
    ),
    (
        "CREATE DATABASE condition_db CHARACTER SET utf8mb4;",
        "CREATE DATABASE IF NOT EXISTS condition_db_test CHARACTER SET utf8mb4;",
    ),
    ("USE condition_db;", "USE condition_db_test;"),
):
    assert text.count(old) == 1
    text = text.replace(old, new, 1)
out = root / "evidence" / "condition_db_test.sql"
out.parent.mkdir(exist_ok=True)
if out.exists():
    raise SystemExit(
        f"{out} already exists; use existing copy or remove it deliberately."
    )
out.write_text(text, encoding="utf-8")
print("Generated", out, ". Import only into an empty dedicated schema.")
