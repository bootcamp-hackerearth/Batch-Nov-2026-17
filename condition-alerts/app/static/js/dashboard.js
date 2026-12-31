import { get } from "./api.js";
import { byId, show, badge } from "./ui.js";
import { loadSummary } from "./detection.js";

function resetOverview(message = "Loading dashboard overview…") {
  byId("asset-grid").replaceChildren();
  byId("health-counts").textContent = message;
}

async function loadOverview() {
  resetOverview();
  try {
    const assets = await get("/assets");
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
    return true;
  } catch (error) {
    resetOverview(`Dashboard overview unavailable. ${error.message}`);
    return false;
  }
}

const refresh = byId("refresh-dashboard");
async function refreshDashboard() {
  refresh.disabled = true;
  show("message", "");
  show("error", "");
  try {
    const refreshed = await Promise.all([loadOverview(), loadSummary()]);
    if (!refreshed.every(Boolean)) {
      show("error", "Dashboard data could not be fully refreshed. Please try again.");
    }
  } finally {
    refresh.disabled = false;
  }
}
refresh.addEventListener("click", refreshDashboard);
refreshDashboard();
