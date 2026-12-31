import { get } from "./api.js";
import { byId, show, clearMessages, badge, clearTable, renderRows, tableState } from "./ui.js";

function silentState(message) {
  const item = document.createElement("li");
  item.textContent = message;
  byId("silent-list").replaceChildren(item);
}

async function loadHealth() {
  byId("refresh").disabled = true;
  clearMessages();
  clearTable("sensors-table");
  silentState("Loading silent sensors…");
  try {
    const rows = await get("/health/sensors");
    renderRows("sensors-table", rows, ({ sensor_id, last_reading_time, status }) => [
      sensor_id, last_reading_time ?? "No reading", badge(status),
    ], "No sensors found.");
    const silent = rows.filter(r => r.status === "silent");
    if (!silent.length) {
      silentState("No silent sensors.");
    } else {
      byId("silent-list").replaceChildren(...silent.map(sensor => {
        const item = document.createElement("li");
        item.textContent = `${sensor.sensor_id} (last reading ${sensor.last_reading_time ?? "none"})`;
        return item;
      }));
    }
  } catch (error) {
    show("error", error.message);
    tableState("sensors-table", "Sensor health unavailable.");
    silentState("Silent sensors unavailable. Please refresh to try again.");
  } finally {
    byId("refresh").disabled = false;
  }
}

byId("refresh").addEventListener("click", loadHealth);
loadHealth();
