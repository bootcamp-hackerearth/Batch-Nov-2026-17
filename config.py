import os
from pathlib import Path


def _load_env_file(path):
    path = Path(path)

    if not path.is_file():
        return

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env_file(Path(__file__).with_name(".env"))

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://localhost/condition")
VIB_LIMIT_CLASS_II = float(os.environ.get("VIB_LIMIT_CLASS_II", "7.1"))
VIB_LIMIT_CLASS_I = float(os.environ.get("VIB_LIMIT_CLASS_I", "4.5"))
TEMP_LIMIT_C = float(os.environ.get("TEMP_LIMIT_C", "85"))
ANOMALY_SCORE = float(os.environ.get("ANOMALY_SCORE", "0.70"))
SILENT_MINUTES = int(os.environ.get("SILENT_MINUTES", "30"))
STUCK_MINUTES = int(os.environ.get("STUCK_MINUTES", "60"))
FALSE_ALARM_BUDGET_WEEK = int(os.environ.get("FALSE_ALARM_BUDGET_WEEK", "2"))

