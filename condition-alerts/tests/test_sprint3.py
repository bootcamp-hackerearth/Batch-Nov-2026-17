import json
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"


class TestSprint3(unittest.TestCase):
    def test_page_shells(self):
        for name in ("assets", "alerts", "work_orders", "sensor_health", "detection"):
            with self.subTest(page=name):
                html = (APP / "templates" / f"{name}.html").read_text(encoding="utf-8")
                for landmark in ("<header>", "<nav", "<main", "<footer"):
                    self.assertIn(landmark, html)
                self.assertIn(f'href="{name}.html"', html)

    def test_asset_table(self):
        html = (APP / "templates/assets.html").read_text(encoding="utf-8")
        self.assertIn('id="assets-table"', html)
        self.assertIn('<th scope="col">Asset ID</th>', html)
        self.assertIn('<th scope="col">Health</th>', html)
        self.assertIn('<tbody></tbody>', html)

    def test_dummy_assets(self):
        rows = json.loads((APP / "static/data/assets.json").read_text(encoding="utf-8"))
        self.assertEqual([row["asset_id"] for row in rows],
                         ["A-101", "A-102", "A-103", "A-201", "A-202", "A-203"])
        self.assertEqual({row["health"] for row in rows}, {"ok", "watch", "silent"})

    def test_local_data_source(self):
        js = (APP / "static/js/api.js").read_text(encoding="utf-8")
        self.assertIn("../data/assets.json", js)
        self.assertNotIn("/api/", js)


if __name__ == "__main__":
    unittest.main()