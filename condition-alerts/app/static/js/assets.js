import { get } from "./api.js";
import { byId, badge, show, clearTable, renderRows, tableState } from "./ui.js";

async function loadAssets() {
  byId("refresh").disabled = true;
  show("error", "");
  clearTable("assets-table");
  try {
    const rows = await get("/assets");
    renderRows("assets-table", rows, ({ asset_id, health }) => [asset_id, badge(health)], "No assets found.");
  } catch (error) {
    show("error", error.message);
    tableState("assets-table", "Asset health unavailable.");
  } finally {
    byId("refresh").disabled = false;
  }
}

byId("refresh").addEventListener("click", loadAssets);
loadAssets();