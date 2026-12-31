import { get } from "./api.js";
import { byId, show } from "./ui.js";

export function resetSummary(message = "Loading detection summary…") {
  ["detected", "failures", "rate"].forEach(id => { byId(id).textContent = "—"; });
  show("summary-state", message);
}

export async function loadSummary() {
  resetSummary();
  try {
    const { detected, failures, alerts_per_asset_per_week: rate } = await get("/report/detection");
    Object.entries({ detected, failures, rate }).forEach(([id, value]) => { byId(id).textContent = value; });
    show("summary-state", "");
    return true;
  } catch (error) {
    resetSummary(`Detection summary unavailable. ${error.message}`);
    return false;
  }
}

if (!byId("asset-grid")) {
  const refresh = byId("refresh-summary");
  async function refreshSummary() {
    refresh.disabled = true;
    show("error", "");
    try {
      if (!await loadSummary()) show("error", "Refresh failed. Please try again.");
    } finally {
      refresh.disabled = false;
    }
  }
  refresh.addEventListener("click", refreshSummary);
  refreshSummary();
}
