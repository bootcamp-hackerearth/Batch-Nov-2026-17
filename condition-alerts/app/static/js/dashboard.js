import { get } from "./api.js";
import { byId, show, badge } from "./ui.js";
import { loadSummary } from "./detection.js";
import { isValidDateTime, validateDateRange } from "./validation.js";

function resetOverview(message = "Loading dashboard overview…") {
  byId("asset-grid").replaceChildren();
  byId("health-counts").textContent = message;
  ["asset-count", "open-count", "order-count", "silent-count"].forEach(id => {
    byId(id).textContent = "—";
  });
}

async function loadOverview() {
  resetOverview();
  try {
    const [assets, alerts, orders] = await Promise.all([
      get("/assets"), get("/alerts?status=open"), get("/work-orders"),
    ]);
    byId("asset-grid").replaceChildren(...assets.map(({ asset_id, health }) => {
      const card = document.createElement("article");
      card.className = "card p-3";
      const title = document.createElement("h3");
      title.textContent = asset_id;
      card.append(title, badge(health));
      return card;
    }));
    const count = state => assets.filter(({ health }) => health === state).length;
    byId("health-counts").textContent = `OK: ${count("ok")} · Watch: ${count("watch")} · Silent: ${count("silent")}`;
    const figures = { "asset-count": assets.length, "open-count": alerts.length, "order-count": orders.length, "silent-count": count("silent") };
    Object.entries(figures).forEach(([id, value]) => { byId(id).textContent = value; });
    return true;
  } catch (error) {
    resetOverview(`Dashboard overview unavailable. ${error.message}`);
    return false;
  }
}

const fromInput = byId("from");
const toInput = byId("to");

function clearRangeMessages() {
  show("range-error", "");
  show("range-message", "");
  [fromInput, toInput].forEach(input => {
    input.classList.remove("is-invalid");
    input.removeAttribute("aria-invalid");
  });
}

[fromInput, toInput].forEach(input => {
  input.addEventListener("input", clearRangeMessages);
});

byId("run-form").addEventListener("submit", event => {
  event.preventDefault();
  clearRangeMessages();
  const range = { from: fromInput.value, to: toInput.value };
  const problem = validateDateRange(range);
  if (problem) {
    const fromInvalid = !isValidDateTime(range.from) || problem === "from must not be after to";
    const toInvalid = !isValidDateTime(range.to);
    fromInput.classList.toggle("is-invalid", fromInvalid);
    toInput.classList.toggle("is-invalid", toInvalid);
    fromInput.setAttribute("aria-invalid", String(fromInvalid));
    toInput.setAttribute("aria-invalid", String(toInvalid));
    show("range-error", problem);
    (fromInvalid ? fromInput : toInput).focus();
    return;
  }
  show("range-message", "Date range is valid.");
});

const refresh = byId("refresh-dashboard");
async function refreshDashboard() {
  refresh.disabled = true;
  show("message", "");
  show("error", "");
  try {
    const refreshed = await Promise.all([loadOverview(), loadSummary()]);
    if (!refreshed.every(Boolean)) {
      show("error", "Dashboard data could not be fully refreshed. Please try again.");
    } else {
      show("message", "Dashboard data loaded successfully.");
    }
  } finally {
    refresh.disabled = false;
  }
}
refresh.addEventListener("click", refreshDashboard);
refreshDashboard();
