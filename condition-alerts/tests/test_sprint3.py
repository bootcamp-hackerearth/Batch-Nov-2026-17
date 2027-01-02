import json
import unittest
from pathlib import Path
from datetime import datetime, timedelta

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
        self.assertIn("normalizeReason(reason.value)", alerts)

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


    def test_work_orders_page(self):
        html = (APP / "templates/work_orders.html").read_text(encoding="utf-8")
        self.assertIn('id="orders-table"', html)
        self.assertIn('id="orders-table-state"', html)
        self.assertIn('id="refresh"', html)
        self.assertIn('src="../static/js/work_orders.js"', html)
        for column in ("Order ID", "Alert ID", "Asset", "Indicator",
                       "Source reading (UTC)", "Priority", "Created (UTC)", "Due (UTC)", "Status"):
            self.assertIn(f'<th scope="col">{column}</th>', html)
        self.assertIn('class="table table-hover mb-0 responsive-table"', html)

    def test_dummy_work_orders(self):
        orders = json.loads((APP / "static/data/work_orders.json").read_text(encoding="utf-8"))
        alerts = json.loads((APP / "static/data/alerts.json").read_text(encoding="utf-8"))
        confirmed = {row["alert_id"]: row for row in alerts if row["status"] == "confirmed"}
        self.assertEqual(len(orders), len(confirmed))
        self.assertEqual(len({row["work_order_id"] for row in orders}), len(orders))
        self.assertEqual(len({row["alert_id"] for row in orders}), len(orders))
        hours = {"P1": 24, "P2": 72, "P3": 168}
        priorities = {"A-101": "P1", "A-102": "P2", "A-103": "P3",
                      "A-201": "P1", "A-202": "P2", "A-203": "P3"}
        for order in orders:
            alert = confirmed[order["alert_id"]]
            self.assertEqual(order["asset_id"], alert["asset_id"])
            self.assertEqual(order["work_order_id"], alert["work_order_id"])
            self.assertEqual(order["priority"], priorities[order["asset_id"]])
            created = datetime.fromisoformat(order["created_at"])
            self.assertGreaterEqual(created, datetime.fromisoformat(alert["raised_at"]))
            self.assertEqual(datetime.fromisoformat(order["due_by"]) - created,
                             timedelta(hours=hours[order["priority"]]))
            self.assertEqual(order["status"], "open")

    def test_work_orders_data_source(self):
        api = (APP / "static/js/api.js").read_text(encoding="utf-8")
        js = (APP / "static/js/work_orders.js").read_text(encoding="utf-8")
        self.assertIn("../data/work_orders.json", api)
        self.assertIn('get("/work-orders")', js)
        self.assertIn("readable(order.indicator)", js)
        self.assertIn("order.first_reading_time", js)
        self.assertIn("badge(order.status)", js)
        self.assertIn("clearMessages()", js)
        self.assertIn("Work orders unavailable.", js)
        self.assertNotIn("/api/", api)
        self.assertNotIn('method: "POST"', api)


    def test_dashboard_stat_cards(self):
        html = (APP / "templates/dashboard.html").read_text(encoding="utf-8")
        for field in ("asset-count", "open-count", "order-count", "silent-count"):
            self.assertIn(f'id="{field}"', html)
        self.assertEqual(html.count('class="col-6 col-lg-3"'), 4)
        self.assertIn('id="stats-heading"', html)
        self.assertIn('class="alert alert-success" hidden', html)

    def test_dashboard_stats_source(self):
        js = (APP / "static/js/dashboard.js").read_text(encoding="utf-8")
        self.assertIn('get("/assets")', js)
        self.assertIn('get("/alerts?status=open")', js)
        self.assertIn('get("/work-orders")', js)
        self.assertIn('count("silent")', js)
        self.assertIn('show("message", "Dashboard data loaded successfully.")', js)
        self.assertIn('refreshed.every(Boolean)', js)
        self.assertNotIn("/api/", js)

    def test_responsive_navigation(self):
        for page in (APP / "templates").glob("*.html"):
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                self.assertIn('class="navbar navbar-expand-lg"', html)
                self.assertIn('data-bs-toggle="collapse"', html)
                self.assertIn('data-bs-target="#navigation"', html)
                self.assertIn('aria-controls="navigation"', html)
                self.assertIn('aria-expanded="false"', html)
                self.assertIn('aria-label="Toggle navigation"', html)
                self.assertIn('class="collapse navbar-collapse" id="navigation"', html)
                self.assertIn('class="navbar-nav ms-lg-auto"', html)
                self.assertIn('bootstrap.bundle.min.js', html)

    def test_health_badge_icons(self):
        js = (APP / "static/js/ui.js").read_text(encoding="utf-8")
        icons = APP / "static/vendor/bootstrap-icons"
        css = (icons / "bootstrap-icons.min.css").read_text(encoding="utf-8")
        for icon in ("check-circle", "eye", "volume-mute"):
            self.assertIn(f'"{icon}"', js)
            self.assertIn(f".bi-{icon}::before", css)
        self.assertIn('icon.setAttribute("aria-hidden", "true")', js)
        self.assertIn("span.append(readable(value))", js)
        for page in (APP / "templates").glob("*.html"):
            self.assertIn('href="../static/vendor/bootstrap-icons/bootstrap-icons.min.css"',
                          page.read_text(encoding="utf-8"))
        self.assertTrue((icons / "LICENSE").is_file())
        self.assertEqual((icons / "fonts/bootstrap-icons.woff").read_bytes()[:4], b"wOFF")
        self.assertEqual((icons / "fonts/bootstrap-icons.woff2").read_bytes()[:4], b"wOF2")


    def test_alert_search_field(self):
        html = (APP / "templates/alerts.html").read_text(encoding="utf-8")
        self.assertIn('for="search">Search by asset ID or indicator', html)
        self.assertIn('id="search" type="search"', html)
        self.assertIn('role="search"', html)

    def test_alert_search_debounce(self):
        js = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        self.assertIn('search.addEventListener("input"', js)
        self.assertIn("clearTimeout(searchTimer)", js)
        self.assertIn("searchTimer = setTimeout(", js)
        self.assertIn("}, 300);", js)
        self.assertIn("if (available && !reviewing) draw()", js)

    def test_alert_search_filter(self):
        js = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        self.assertIn("search.value.trim().toLowerCase()", js)
        self.assertIn("rows.filter(", js)
        self.assertIn("rowStatus === status.value", js)
        self.assertIn("[asset_id, indicator, readable(indicator)]", js)
        self.assertIn(".includes(renderedTerm)", js)
        self.assertIn('"No alerts match."', js)
        self.assertIn("search.disabled = pending", js)
        self.assertIn("available = false", js)


    def test_rule_date_range_form(self):
        html = (APP / "templates/dashboard.html").read_text(encoding="utf-8")
        self.assertIn('id="run-form" novalidate', html)
        for field in ("from", "to"):
            self.assertIn(f'for="{field}"', html)
            self.assertIn(f'id="{field}" name="{field}"', html)
        self.assertEqual(html.count('type="datetime-local"'), 2)
        self.assertIn('id="range-error"', html)
        self.assertIn('id="range-message"', html)
        self.assertIn("Check date range", html)

    def test_date_range_validation(self):
        js = (APP / "static/js/validation.js").read_text(encoding="utf-8")
        self.assertIn("export function validateDateRange({ from, to })", js)
        self.assertIn("Expected ISO datetime", js)
        self.assertIn("from must not be after to", js)
        self.assertIn('Date.parse(from + "Z") > Date.parse(to + "Z")', js)
        dashboard = (APP / "static/js/dashboard.js").read_text(encoding="utf-8")
        self.assertIn("validateDateRange(range)", dashboard)
        self.assertIn('show("range-error", problem)', dashboard)
        self.assertIn('show("range-message", "Date range is valid.")', dashboard)
        self.assertIn('input.removeAttribute("aria-invalid")', dashboard)
        self.assertNotIn('post("/rules/run"', dashboard)

    def test_shared_reason_validation(self):
        js = (APP / "static/js/validation.js").read_text(encoding="utf-8")
        self.assertIn("Reason must contain 1 to 200 characters", js)
        self.assertIn("[...normalizeReason(reason)].length", js)
        alerts = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        api = (APP / "static/js/api.js").read_text(encoding="utf-8")
        self.assertIn('from "./validation.js"', alerts)
        self.assertIn('from "./validation.js"', api)
        self.assertIn("validateReason(value)", alerts)
        self.assertIn("showReasonError(problem)", alerts)
        self.assertIn("validateReason(reason)", api)
        self.assertIn("new ApiError(problem, 422)", api)


    def test_alert_table_class(self):
        js = (APP / "static/js/alert_table.js").read_text(encoding="utf-8")
        self.assertIn("export class AlertTable", js)
        self.assertIn("constructor(table, onAction)", js)
        self.assertEqual(js.count('addEventListener("click"'), 1)
        self.assertIn('event.target.closest("button[data-action]")', js)
        self.assertIn("table.contains(button)", js)
        self.assertIn("return onAction(button)", js)
        self.assertIn('button[data-alert-id=', js)
        self.assertIn('closest("tr")', js)
        self.assertIn("row.cells[6].replaceChildren(badge(alert.status))", js)
        self.assertIn("row.cells[7].textContent = note", js)
        self.assertIn("row.cells[6].tabIndex = -1", js)

    def test_in_place_alert_review(self):
        js = (APP / "static/js/alerts.js").read_text(encoding="utf-8")
        self.assertIn('import { AlertTable } from "./alert_table.js";', js)
        self.assertIn('new AlertTable(byId("alerts-table"), handle)', js)
        self.assertIn("Object.assign(alert, changes)", js)
        self.assertIn("table.update(alert, note)", js)
        self.assertIn("returnTo = updatedCell ?? status", js)
        self.assertIn('rows = rows.filter(row => row.status === status.value)', js)
        self.assertIn('status: "confirmed"', js)
        self.assertIn('status: "false_alarm"', js)
        self.assertIn("false_alarm_reason: value", js)
        self.assertIn("Reviewed alerts remain visible until the next search, status change or refresh.", js)
        confirm = js.split("async function review(alert) {", 1)[1].split("} catch (error)", 1)[0]
        self.assertIn("updateReviewedAlert(alert", confirm)
        self.assertNotIn("loadAlerts()", confirm)
        reject = js.split('await post(`/alerts/${selectedAlert.alert_id}/false-alarm`', 1)[1].split("} catch (error)", 1)[0]
        self.assertIn("updateReviewedAlert(selectedAlert", reject)
        self.assertNotIn("loadAlerts()", reject)


if __name__ == "__main__":
    unittest.main()
