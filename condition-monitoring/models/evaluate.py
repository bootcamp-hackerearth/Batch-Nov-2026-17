"""Project-facing evaluation functions."""

from evaluation.metrics import evaluate_alerts
from storage import load_records


def run_evaluation() -> dict:
    return evaluate_alerts(load_records("alerts"), load_records("failures"))


if __name__ == "__main__":
    print(run_evaluation())


def evaluate_candidates(thresholds, test_from, test_to):
    from main import _asset_windows
    from evaluation.metrics import sweep_thresholds
    assets = load_records('assets')
    from models.train import baseline_at
    from datetime import datetime
    return sweep_thresholds({a['asset_id']:_asset_windows(a) for a in assets}, assets, load_records('failures'), [*thresholds, baseline_at(datetime.now())], test_from, test_to)
