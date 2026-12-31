import json
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"


class TestSprint3(unittest.TestCase):
    def test_page_shells(self):
        for name in ("dashboard", "assets", "alerts", "work_orders", "sensor_health", "detection"):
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


    def test_alert_table(self):
        html = (APP / "templates/alerts.html").read_text(encoding="utf-8")
        self.assertIn('id="alerts-table"', html)
        self.assertIn('for="status-filter"', html)
        self.assertIn('id="refresh-alerts"', html)
        self.assertEqual(html.count("<th "), html.count('scope="col"'))
        for status in ("open", "confirmed", "false_alarm"):
            self.assertIn(f'value="{status}"', html)

    def test_dummy_alerts(self):
        rows = json.loads((APP / "static/data/alerts.json").read_text(encoding="utf-8"))
        assets = json.loads((APP / "static/data/assets.json").read_text(encoding="utf-8"))
        asset_ids = {row["asset_id"] for row in assets}
        self.assertEqual(len({row["alert_id"] for row in rows}), len(rows))
        self.assertTrue(all(row["asset_id"] in asset_ids for row in rows))
        self.assertEqual({row["status"] for row in rows}, {"open", "confirmed", "false_alarm"})
        self.assertEqual({row["asset_id"] for row in rows if row["status"] == "open"},
                         {row["asset_id"] for row in assets if row["health"] == "watch"})

    def test_skip_links(self):
        for page in (APP / "templates").glob("*.html"):
            html = page.read_text(encoding="utf-8")
            self.assertIn('class="skip-link" href="#main"', html)
            self.assertIn('id="main"', html)

    def test_alert_data_source(self):
        js = (APP / "static/js/api.js").read_text(encoding="utf-8")
        self.assertIn("../data/alerts.json", js)
        self.assertNotIn("/api/", js)


    def test_confirm_action(self):
        js = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        self.assertIn('button.textContent = "Confirm"', js)
        self.assertIn("window.confirm(", js)
        self.assertIn("result.work_order_id", js)
        self.assertIn("result.due_by", js)

    def test_local_review_storage(self):
        js = (APP / "static/js/api.js").read_text(encoding="utf-8")
        self.assertIn("mfg-cp-05-demo-reviews", js)
        self.assertIn("localStorage.setItem", js)
        self.assertNotIn("/api/", js)
        self.assertNotIn('method: "POST"', js)


    def test_frontend_entry(self):
        html = (APP / "templates/assets.html").read_text(encoding="utf-8")
        self.assertIn('id="assets-table"', html)
        self.assertIn('src="../static/js/assets.js"', html)
        self.assertNotIn("url_for", html)

    def test_only_required_alert_controls(self):
        html = (APP / "templates/alerts.html").read_text(encoding="utf-8")
        alerts = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        api = (APP / "static/js/api.js").read_text(encoding="utf-8")
        for name in ("export-alerts", "reset-demo", "Export current JSON", "Reset demo"):
            self.assertNotIn(name, html)
        for name in ("getCurrentAlerts", "resetDemo", "exportCurrentAlerts", "resetAlerts", "alerts-current.json"):
            self.assertNotIn(name, alerts)
            self.assertNotIn(name, api)
        self.assertIn('id="refresh-alerts"', html)
        self.assertIn("localStorage.setItem", api)


    def test_false_alarm_form(self):
        html = (APP / "templates/alerts.html").read_text(encoding="utf-8")
        alerts = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        self.assertIn('id="false-alarm-form"', html)
        self.assertIn('for="false-alarm-reason"', html)
        self.assertIn('name="reason" rows="3" required', html)
        self.assertIn('reject.textContent = "False alarm"', alerts)
        self.assertIn("reason.value.trim()", alerts)

    def test_false_alarm_mock_review(self):
        api = (APP / "static/js/api.js").read_text(encoding="utf-8")
        self.assertIn("confirm|false-alarm", api)
        self.assertIn('status: "false_alarm"', api)
        self.assertIn("work_order_id: null", api)
        self.assertIn("false_alarm_reason: reason", api)
        self.assertIn("422", api)
        self.assertIn("409", api)
        self.assertNotIn("/api/", api)

    def test_review_action_layout(self):
        css = (APP / "static/css/styles.css").read_text(encoding="utf-8")
        self.assertIn(".action-group", css)
        self.assertIn("display: flex;", css)
        self.assertIn("flex-wrap: wrap;", css)
        self.assertIn("justify-self: start;", css)


    def test_dashboard_page(self):
        html = (APP / "templates/dashboard.html").read_text(encoding="utf-8")
        self.assertIn('id="asset-grid"', html)
        self.assertIn('class="dashboard-grid mb-3"', html)
        self.assertIn('id="health-counts"', html)
        self.assertIn('id="refresh-dashboard"', html)
        self.assertIn('href="dashboard.html"', html)
        self.assertNotIn("url_for", html)
        for page in (APP / "templates").glob("*.html"):
            self.assertIn('href="dashboard.html"', page.read_text(encoding="utf-8"))

    def test_detection_summary(self):
        data = json.loads((APP / "static/data/detection.json").read_text(encoding="utf-8"))
        self.assertTrue(0 <= data["detected"] <= data["failures"])
        self.assertGreaterEqual(data["alerts_per_asset_per_week"], 0)
        for name in ("dashboard", "detection"):
            html = (APP / "templates" / f"{name}.html").read_text(encoding="utf-8")
            for field in ("failures", "detected", "rate", "summary-state"):
                self.assertIn(f'id="{field}"', html)

    def test_dashboard_data_source(self):
        api = (APP / "static/js/api.js").read_text(encoding="utf-8")
        dashboard = (APP / "static/js/dashboard.js").read_text(encoding="utf-8")
        detection = (APP / "static/js/detection.js").read_text(encoding="utf-8")
        self.assertIn("../data/detection.json", api)
        self.assertIn('get("/assets")', dashboard)
        self.assertIn('badge(health)', dashboard)
        self.assertIn('get("/report/detection")', detection)
        self.assertNotIn("/api/", api)

    def test_dashboard_grid(self):
        css = (APP / "static/css/styles.css").read_text(encoding="utf-8")
        self.assertIn(".dashboard-grid", css)
        self.assertIn(".result-grid", css)
        self.assertIn("grid-template-columns: minmax(0, 1fr)", css)
        self.assertIn("grid-template-columns: repeat(2, minmax(0, 1fr))", css)
        self.assertIn("grid-template-columns: repeat(3, minmax(0, 1fr))", css)


    def test_sensor_health_page(self):
        html = (APP / "templates/sensor_health.html").read_text(encoding="utf-8")
        self.assertIn('id="sensors-table"', html)
        self.assertIn('id="silent-list"', html)
        self.assertIn('id="refresh"', html)
        self.assertIn('<th scope="col">Sensor ID</th>', html)
        self.assertIn('<th scope="col">Latest reading (UTC)</th>', html)
        self.assertIn('<th scope="col">Status</th>', html)

    def test_dummy_sensor_health(self):
        rows = json.loads((APP / "static/data/sensors.json").read_text(encoding="utf-8"))
        assets = json.loads((APP / "static/data/assets.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 18)
        self.assertEqual(len({row["sensor_id"] for row in rows}), 18)
        self.assertEqual({row["asset_id"] for row in rows}, {row["asset_id"] for row in assets})
        self.assertEqual({row["sensor_id"] for row in rows if row["status"] == "silent"}, {"S-A202-TMP"})
        self.assertEqual({row["asset_id"] for row in rows if row["status"] == "silent"},
                         {row["asset_id"] for row in assets if row["health"] == "silent"})

    def test_sensor_data_source(self):
        api = (APP / "static/js/api.js").read_text(encoding="utf-8")
        js = (APP / "static/js/sensor_health.js").read_text(encoding="utf-8")
        self.assertIn("../data/sensors.json", api)
        self.assertIn('get("/health/sensors")', js)
        self.assertIn('r.status === "silent"', js)
        self.assertNotIn("/api/", api)

    def test_responsive_grid(self):
        css = (APP / "static/css/styles.css").read_text(encoding="utf-8")
        for breakpoint in ("max-width: 991.98px", "min-width: 576px", "min-width: 992px"):
            self.assertIn(breakpoint, css)
        self.assertIn("justify-self: start;", css)


if __name__ == "__main__":
    unittest.main()
