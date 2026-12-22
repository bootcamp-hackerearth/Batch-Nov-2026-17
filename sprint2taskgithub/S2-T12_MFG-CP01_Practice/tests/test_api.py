import unittest
from app import create_app, db

class ItemApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
        self.client = self.app.test_client()
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            from app.models import Item
            db.session.add(Item(name="Bearing", lot_size_rule="LOT_FOR_LOT", lead_time=7))
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_valid_put(self):
        response = self.client.put("/api/v1/items/1", json={"lot_size_rule": "FIXED", "lead_time": 10})
        self.assertEqual(response.status_code, 200)

    def test_invalid_lot_size_rule(self):
        response = self.client.put("/api/v1/items/1", json={"lot_size_rule": "WRONG"})
        self.assertEqual(response.status_code, 422)

    def test_invalid_lead_time(self):
        response = self.client.put("/api/v1/items/1", json={"lead_time": 999})
        self.assertEqual(response.status_code, 422)

    def test_missing_item(self):
        response = self.client.put("/api/v1/items/999", json={"lead_time": 10})
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    unittest.main()
