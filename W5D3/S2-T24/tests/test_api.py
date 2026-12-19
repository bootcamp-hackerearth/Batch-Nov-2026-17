import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from app import app
from logic import evaluate_threshold_windows

@pytest.fixture()
def client():
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "seed_demo.py"], cwd=root, check=True, capture_output=True)
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c

def test_model_metrics_200(client):
    response = client.get("/api/v1/models/MODEL-001/metrics")
    assert response.status_code == 200
    body = response.get_json()
    assert body["recall_at_budget"] == 0.80
    assert body["precision_test"] == 0.90
    assert body["median_lead_hours"] == 12.5

def test_unknown_model_404(client):
    assert client.get("/api/v1/models/UNKNOWN/metrics").status_code == 404

def test_t01_threshold_three_high_windows():
    assert evaluate_threshold_windows([7.2, 7.2, 7.2], threshold=7.1) is True

def test_t02_two_high_then_normal_no_alert():
    assert evaluate_threshold_windows([7.2, 7.2, 6.8], threshold=7.1) is False

def test_t02_three_consecutive_high_windows_alert():
    assert evaluate_threshold_windows([7.2, 7.2, 7.2], threshold=7.1) is True
