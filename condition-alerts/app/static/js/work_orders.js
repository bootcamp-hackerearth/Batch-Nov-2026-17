import { get } from "./api.js";
import { byId, show, clearMessages, badge, readable, clearTable, renderRows, tableState } from "./ui.js";

async function loadOrders() {
  byId("refresh").disabled = true;
  clearMessages();
  clearTable("orders-table");
  try {
    const orders = await get("/work-orders");
    renderRows("orders-table", orders, order => [
      order.work_order_id, order.alert_id, order.asset_id, readable(order.indicator),
      order.first_reading_time,
      order.priority, order.created_at, order.due_by, badge(order.status),
    ], "No work orders yet. Confirm an open alert to create a work order.");
  } catch (error) {
    show("error", error.message);
    tableState("orders-table", "Work orders unavailable.");
  } finally {
    byId("refresh").disabled = false;
  }
}
byId("refresh").addEventListener("click", loadOrders);
loadOrders();
