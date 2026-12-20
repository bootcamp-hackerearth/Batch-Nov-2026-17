import pytest
from app import create_app
from app.extensions import db
class TestConfig:
    TESTING=True
    SECRET_KEY="test"
    SQLALCHEMY_DATABASE_URI="sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    AS_OF_TIME="2026-06-30T10:00:00"
@pytest.fixture
def app():
    app=create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove(); db.drop_all()
@pytest.fixture
def client(app):
    test_client = app.test_client()
    return test_client
