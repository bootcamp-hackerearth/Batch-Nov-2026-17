import { get } from "./api.js";
import { byId, show, clearMessages, badge, readable, clearTable, renderRows, tableState } from "./ui.js";

const status = byId("status-filter");
let rows = [];
let latest = 0;

function reviewCell(alert) {
  if (alert.status === "confirmed") return `Work order #${alert.work_order_id}`;
  if (alert.status === "false_alarm") return alert.false_alarm_reason ?? "—";
  return "Awaiting review";
}

function draw() {
  const visible = rows;
  renderRows("alerts-table", visible, alert => [
    alert.alert_id, alert.asset_id, readable(alert.indicator), alert.alert_type,
    alert.first_reading_time, alert.raised_at, badge(alert.status), reviewCell(alert),
  ], "No alerts match.");
}

async function loadAlerts() {
  const request = ++latest;
  clearMessages();
  rows = [];
  clearTable("alerts-table", "Loading alerts…");
  try {
    const result = await get(`/alerts?status=${status.value}`);
    if (request !== latest) return;
    rows = result;
    draw();
  } catch (error) {
    if (request !== latest) return;
    show("error", error.message);
    tableState("alerts-table", "Alerts unavailable.");
  }
}

status.addEventListener("change", loadAlerts);
byId("refresh-alerts").addEventListener("click", loadAlerts);
byId("filter-form").addEventListener("submit", event => event.preventDefault());

loadAlerts();
