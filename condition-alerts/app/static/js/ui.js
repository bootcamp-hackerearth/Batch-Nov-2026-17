export const byId = id => document.getElementById(id);

export function show(id, text) {
  const element = byId(id);
  element.textContent = text;
  element.hidden = !text;
}

export const clearMessages = () => {
  show("message", "");
  show("error", "");
};

const labels = {
  ok: "OK", watch: "Watch", silent: "Silent", open: "Open",
  confirmed: "Confirmed", false_alarm: "False alarm", closed: "Closed",
  vibration_rms: "Vibration RMS", temperature: "Temperature", current: "Current",
};
export const readable = value => labels[value] || value;

export function badge(value) {
  const span = document.createElement("span");
  span.className = "status-pill";
  if (Object.hasOwn(labels, value)) span.classList.add(`status-${value}`);
  const icons = { ok: "check-circle", watch: "eye", silent: "volume-mute" };
  if (Object.hasOwn(icons, value)) {
    const icon = document.createElement("i");
    icon.className = `bi bi-${icons[value]} me-1`;
    icon.setAttribute("aria-hidden", "true");
    span.append(icon);
  }
  span.append(readable(value));
  return span;
}

export function tableState(id, message) {
  show(`${id}-state`, message);
}

export function clearTable(id, message = "Loading data…") {
  byId(id).tBodies[0].replaceChildren();
  tableState(id, message);
}

export function renderRows(id, rows, mapRow, emptyText = "No records found.") {
  const table = byId(id);
  const columns = [...table.tHead.rows[0].cells].map(cell => cell.textContent);
  table.setAttribute("role", "table");
  table.querySelectorAll("thead, tbody").forEach(e => e.setAttribute("role", "rowgroup"));
  table.tHead.rows[0].setAttribute("role", "row");
  [...table.tHead.rows[0].cells].forEach(c => c.setAttribute("role", "columnheader"));
  const fragment = document.createDocumentFragment();
  rows.forEach(row => {
    const tr = document.createElement("tr");
    tr.setAttribute("role", "row");
    mapRow(row).forEach((value, index) => {
      const td = document.createElement("td");
      td.setAttribute("role", "cell");
      td.dataset.label = columns[index];
      if (value instanceof Node) td.append(value);
      else td.textContent = value ?? "—";
      tr.append(td);
    });
    fragment.append(tr);
  });
  table.tBodies[0].replaceChildren(fragment);
  tableState(id, rows.length ? "" : emptyText);
}

