import { get, post } from "./api.js";
import { byId, show, clearMessages, badge, readable, clearTable, renderRows, tableState } from "./ui.js";

const status = byId("status-filter");
const refresh = byId("refresh-alerts");
let rows = [];
let latest = 0;
let returnTo;
let reviewing = false;

function setReviewPending(pending) {
  reviewing = pending;
  status.disabled = pending;
  refresh.disabled = pending;
  byId("alerts-table").querySelectorAll("button[data-action]").forEach(button => {
    button.disabled = pending;
  });
}

function restoreFocus() {
  const target = returnTo?.isConnected && !returnTo.disabled ? returnTo : status;
  target.focus();
}

function reviewCell(alert) {
  if (alert.status === "confirmed") return `Work order #${alert.work_order_id}`;
  if (alert.status === "false_alarm") return alert.false_alarm_reason ?? "—";
  const group = document.createElement("div");
  group.className = "action-group";
  const actions = [["confirm", "Confirm"]];
  actions.forEach(([action, label]) => {
    const button = document.createElement("button");
    button.type = "button";
    button.disabled = reviewing;
    button.className = action === "confirm" ? "btn btn-primary btn-sm" : "btn btn-outline-secondary btn-sm";
    button.textContent = label;
    Object.assign(button.dataset, { action, alertId: alert.alert_id });
    button.setAttribute("aria-label", `${label} alert ${alert.alert_id} for ${alert.asset_id}`);
    group.append(button);
  });
  return group;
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

function refreshAlerts() {
  if (reviewing) return;
  clearMessages();
  loadAlerts();
}

status.addEventListener("change", refreshAlerts);
refresh.addEventListener("click", refreshAlerts);
byId("filter-form").addEventListener("submit", event => event.preventDefault());

async function review(alert, action, body) {
  clearMessages();
  try {
    const result = await post(`/alerts/${alert.alert_id}/${action}`, body);
    Object.assign(alert, action === "confirm"
      ? { status: "confirmed", work_order_id: result.work_order_id }
      : { status: "false_alarm", false_alarm_reason: body.reason });
    const note = action === "confirm"
      ? `Work order #${result.work_order_id} (${result.priority}), due ${result.due_by} UTC`
      : body.reason;
    show("message", `Alert #${alert.alert_id}: ${readable(alert.status)}. ${note}`);
    await loadAlerts();
    returnTo = status;
    return "";
  } catch (error) {
    if (error.status === 409 || error.uncertain) {
      await loadAlerts();
      returnTo = status;
    }
    const text = `${error.status ?? ""} ${error.message}`.trim();
    show("error", text);
    return text;
  }
}

async function handle(button) {
  const alert = rows.find(row => String(row.alert_id) === button.dataset.alertId);
  if (!alert || reviewing || alert.status !== "open") return;
  returnTo = button;
  if (!window.confirm(`Confirm alert #${alert.alert_id} for ${alert.asset_id} and create a work order?`)) return;
  setReviewPending(true);
  try {
    await review(alert, "confirm");
  } finally {
    setReviewPending(false);
    restoreFocus();
  }
}

byId("alerts-table").addEventListener("click", event => {
  const button = event.target.closest("button[data-action]");
  if (button) handle(button);
});

loadAlerts();
