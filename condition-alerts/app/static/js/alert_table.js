import { badge } from "./ui.js";

export class AlertTable {
  constructor(table, onAction) {
    this.table = table;
    table.addEventListener("click", event => {
      const button = event.target.closest("button[data-action]");
      if (button && table.contains(button)) return onAction(button);
    });
  }

  update(alert, note) {
    const row = this.table.querySelector(`button[data-alert-id="${alert.alert_id}"]`)?.closest("tr");
    if (!row) return;

    row.cells[6].replaceChildren(badge(alert.status));
    row.cells[7].textContent = note;
    row.cells[6].tabIndex = -1;
    return row.cells[6];
  }
}
