from datetime import datetime, timedelta, timezone
import json
import subprocess
import sys

import pytest

from app import app, DB_PATH
from seed_demo import DB_PATH as SEED_DB_PATH


@pytest.fixture()
def client():
    subprocess.run([sys.executable, "seed_demo.py"], check=True, capture_output=True, text=True)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_record_failure_created(client):
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    response = client.post(
        "/api/v1/failures",
        json={"asset_id": "M-101", "failed_at": past, "failure_mode": "bearing"},
    )
    assert response.status_code == 201
    assert "failure_id" in response.get_json()


def test_future_failure_returns_422(client):
    future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    response = client.post(
        "/api/v1/failures",
        json={"asset_id": "M-101", "failed_at": future, "failure_mode": "bearing"},
    )
    assert response.status_code == 422


def test_training_accepted_then_conflict(client):
    body = {
        "train_to": "2026-12-10T00:00:00Z",
        "test_from": "2026-12-11T00:00:00Z",
    }
    first = client.post("/api/v1/models/train", json=body)
    second = client.post("/api/v1/models/train", json=body)
    assert first.status_code == 202
    assert "version" in first.get_json()
    assert second.status_code == 409
