import { get, post } from "./api.js";
import { normalizeReason, validateReason } from "./validation.js";
import { AlertTable } from "./alert_table.js";
import { byId, show, clearMessages, badge, readable, clearTable, renderRows, tableState } from "./ui.js";

const status = byId("status-filter");
const refresh = byId("refresh-alerts");
const search = byId("search");
let rows = [];
let latest = 0;
let available = false;
let searchTimer;
let renderedTerm = "";
let returnTo;
let reviewing = false;
let selectedAlert;

const modal = byId("review-modal");
const dialog = new bootstrap.Modal(modal);
const reason = byId("false-alarm-reason");
const submit = byId("review-submit");

function setReviewPending(pending) {
  reviewing = pending;
  status.disabled = pending;
  refresh.disabled = pending;
  search.disabled = pending;
  if (pending) clearTimeout(searchTimer);
  byId("alerts-table").querySelectorAll("button[data-action]").forEach(button => {
    button.disabled = pending;
  });
  if (!pending && available && search.value.trim().toLowerCase() !== renderedTerm) {
    draw();
  }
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
  const button = document.createElement("button");
  button.type = "button";
  button.disabled = reviewing;
  button.className = "btn btn-primary btn-sm";
  button.textContent = "Confirm";
  Object.assign(button.dataset, { action: "confirm", alertId: String(alert.alert_id) });
  button.setAttribute("aria-label", `Confirm alert ${alert.alert_id} for ${alert.asset_id}`);
  const reject = document.createElement("button");
  reject.type = "button";
  reject.disabled = reviewing;
  reject.className = "btn btn-outline-primary btn-sm";
  reject.textContent = "False alarm";
  Object.assign(reject.dataset, { action: "false-alarm", alertId: String(alert.alert_id) });
  reject.setAttribute("aria-label", `Mark alert ${alert.alert_id} for ${alert.asset_id} as false alarm`);
  group.append(button, reject);
  return group;
}

function draw() {
  clearTimeout(searchTimer);
  renderedTerm = search.value.trim().toLowerCase();
  const visible = rows.filter(({ asset_id, indicator, status: rowStatus }) =>
    rowStatus === status.value &&
    [asset_id, indicator, readable(indicator)].some(text =>
      text.toLowerCase().includes(renderedTerm)
    )
  );
  renderRows("alerts-table", visible, alert => [
    alert.alert_id, alert.asset_id, readable(alert.indicator), alert.alert_type,
    alert.first_reading_time, alert.raised_at, badge(alert.status), reviewCell(alert),
  ], "No alerts match.");
}

async function loadAlerts() {
  const request = ++latest;
  clearTimeout(searchTimer);
  rows = [];
  available = false;
  clearTable("alerts-table", "Loading alerts…");
  try {
    const result = await get(`/alerts?status=${status.value}`);
    if (request !== latest) return;
    rows = result;
    draw();
    available = true;
  } catch (error) {
    if (request !== latest) return;
    show("error", error.message);
    tableState("alerts-table", "Alerts unavailable.");
  }
}

function refreshAlerts() {
  if (reviewing) return;
  clearMessages();
  return loadAlerts();
}

status.addEventListener("change", refreshAlerts);
refresh.addEventListener("click", refreshAlerts);
byId("filter-form").addEventListener("submit", event => event.preventDefault());

search.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    if (available && !reviewing) draw();
  }, 300);
});

function updateReviewedAlert(alert, changes, note) {
  Object.assign(alert, changes);
  const updatedCell = table.update(alert, note);
  returnTo = updatedCell ?? status;
  rows = rows.filter(row => row.status === status.value);
  if (updatedCell) {
    tableState("alerts-table", "Reviewed alerts remain visible until the next search, status change or refresh.");
  }
}

async function review(alert) {
  clearMessages();
  try {
    const result = await post(`/alerts/${alert.alert_id}/confirm`);
    const note = `Work order #${result.work_order_id} (${result.priority}), due ${result.due_by} UTC`;
    show("message", `Alert #${alert.alert_id}: Confirmed. ${note}`);
    updateReviewedAlert(alert, {
      status: "confirmed",
      work_order_id: result.work_order_id
    }, note);
  } catch (error) {
    if (error.status === 409) {
      await loadAlerts();
      returnTo = status;
    }
    const text = `${error.status ?? ""} ${error.message}`.trim();
    show("error", text);
  }
}

async function handle(button) {
  const alert = rows.find(row => String(row.alert_id) === button.dataset.alertId);
  if (!alert || reviewing || alert.status !== "open") return;
  returnTo = button;
  if (button.dataset.action === "false-alarm") {
    openFalseAlarm(alert);
    return;
  }
  if (!window.confirm(`Confirm alert #${alert.alert_id} for ${alert.asset_id} and create a work order?`)) return;
  setReviewPending(true);
  try {
    await review(alert);
  } finally {
    setReviewPending(false);
    restoreFocus();
  }
}

function clearReasonError() {
  show("reason-error", "");
  reason.classList.remove("is-invalid");
  reason.removeAttribute("aria-invalid");
}

function showReasonError(message) {
  show("reason-error", message);
  reason.classList.add("is-invalid");
  reason.setAttribute("aria-invalid", "true");
  reason.focus();
}

function openFalseAlarm(alert) {
  clearTimeout(searchTimer);
  clearMessages();
  selectedAlert = alert;
  reason.value = "";
  clearReasonError();
  byId("review-description").textContent =
    `Mark alert #${alert.alert_id} for ${alert.asset_id} as a false alarm. No work order will be created.`;
  dialog.show();
}

function setFormPending(pending) {
  if (pending) modal.focus();
  reason.disabled = pending;
  submit.disabled = pending;
  byId("review-close").disabled = pending;
  byId("review-cancel").disabled = pending;
}

modal.addEventListener("shown.bs.modal", () => reason.focus());
modal.addEventListener("hide.bs.modal", event => {
  if (reviewing) event.preventDefault();
});
modal.addEventListener("hidden.bs.modal", () => {
  selectedAlert = undefined;
  clearReasonError();
  if (available && search.value.trim().toLowerCase() !== renderedTerm) {
    draw();
  }
  restoreFocus();
});

modal.addEventListener("keydown", event => {
  if (event.key !== "Tab") return;
  const controls = [...modal.querySelectorAll("button:not(:disabled), textarea:not(:disabled)")];
  const first = controls[0];
  const last = controls[controls.length - 1];
  if (!first) {
    event.preventDefault();
    modal.focus();
  } else if (event.shiftKey && (document.activeElement === first || !controls.includes(document.activeElement))) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});

reason.addEventListener("input", clearReasonError);
byId("false-alarm-form").addEventListener("submit", async event => {
  event.preventDefault();
  if (!selectedAlert || reviewing) return;

  const value = normalizeReason(reason.value);
  const problem = validateReason(value);
  if (problem) {
    showReasonError(problem);
    return;
  }

  clearReasonError();
  setReviewPending(true);
  setFormPending(true);
  let close = false;
  let errorMessage = "";
  try {
    await post(`/alerts/${selectedAlert.alert_id}/false-alarm`, { reason: value });
    show("message", `Alert #${selectedAlert.alert_id}: Marked as false alarm.`);
    updateReviewedAlert(selectedAlert, {
      status: "false_alarm",
      false_alarm_reason: value,
      work_order_id: null
    }, value);
    close = true;
  } catch (error) {
    const text = `${error.status ?? ""} ${error.message}`.trim();
    if (error.status === 409) {
      await loadAlerts();
      show("error", text);
      returnTo = status;
      close = true;
    } else {
      errorMessage = text;
    }
  } finally {
    setFormPending(false);
    setReviewPending(false);
    if (close) dialog.hide();
    else showReasonError(errorMessage);
  }
});

const table = new AlertTable(byId("alerts-table"), handle);

loadAlerts();
