"""Test set-up. Most tests use a small in-memory SQLite database built for each test, so they need
no MySQL. tests/test_dataset.py uses the real MySQL dataset and skips itself if it is not available."""
import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "TESTING": True})
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.engine.dispose()                 # the in-memory database disappears with its connection


@pytest.fixture()
def client(app):
    return app.test_client()
