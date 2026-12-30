(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const message = (text, kind = "info") => {
    const box = $("#page-message");
    if (!box) return;
    box.textContent = text;
    box.className = `alert alert-${kind}`;
  };
  const escapeHtml = (value) => String(value ?? "—").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[c]);
  const api = async (url, options = {}) => {
    const response = await fetch(url, {
      headers: { "Accept": "application/json", ...(options.body ? {"Content-Type": "application/json"} : {}) },
      ...options
    });
    let data;
    try { data = await response.json(); } catch { data = {}; }
    if (!response.ok) throw new Error(data.message || data.error || `Request failed (${response.status})`);
    return data;
  };
  const badge = (value) => `<span class="status-badge status-${escapeHtml(String(value).toLowerCase().replaceAll("_","-"))}">${escapeHtml(value)}</span>`;
  const indicatorValue = (asset, key) => {
    const item = asset.indicators?.[key];
    return item ? `${escapeHtml(item.value)} ${escapeHtml(item.unit)}` : "—";
  };

  async function loadAssets() {
    const body = $("#asset-rows"); if (!body) return;
    try {
      const assets = await api("/api/assets");
      body.innerHTML = assets.length ? assets.map(a => `<tr>
        <th scope="row"><strong>${escapeHtml(a.name)}</strong><small class="d-block text-muted">${escapeHtml(a.asset_id)}</small></th>
        <td>${escapeHtml(a.asset_class)}</td><td>${escapeHtml(a.criticality)}</td><td>${escapeHtml(a.zone)}</td>
        <td>${indicatorValue(a,"vibration_rms")}</td><td>${indicatorValue(a,"temperature")}</td><td>${indicatorValue(a,"current")}</td><td>${badge(a.health)}</td>
      </tr>`).join("") : '<tr><td colspan="8">No assets found.</td></tr>';
    } catch (e) { body.innerHTML = `<tr><td colspan="8">${escapeHtml(e.message)}</td></tr>`; }
  }

  async function loadAlerts() {
    const body = $("#alert-rows"); if (!body) return;
    const status = $("#alert-status")?.value || "open";
    try {
      const alerts = await api(`/api/alerts?status=${encodeURIComponent(status)}`);
      body.innerHTML = alerts.length ? alerts.map(a => `<tr data-alert-id="${a.alert_id}">
        <th scope="row">#${a.alert_id}</th><td>${escapeHtml(a.asset_id)}</td><td>${escapeHtml(a.indicator)}</td>
        <td>${escapeHtml(a.alert_type)}</td><td>${escapeHtml(a.raised_at)}</td><td class="alert-status">${badge(a.status)}</td>
        <td>${a.status === "open" ? `<div class="action-stack"><button class="btn btn-sm btn-primary" data-action="confirm" type="button">Confirm</button><label class="visually-hidden" for="reason-${a.alert_id}">False alarm reason for alert ${a.alert_id}</label><input class="form-control form-control-sm reason-input" id="reason-${a.alert_id}" maxlength="200" placeholder="Reason required" required aria-required="true"><button class="btn btn-sm btn-outline-danger" data-action="false-alarm" type="button">False alarm</button></div>` : `Work order: ${escapeHtml(a.work_order_id ?? "—")}`}</td>
      </tr>`).join("") : '<tr><td colspan="7">No alerts for this status.</td></tr>';
    } catch (e) { body.innerHTML = `<tr><td colspan="7">${escapeHtml(e.message)}</td></tr>`; }
  }

  // Event delegation keeps one listener for all alert rows, including refreshed rows.
  $("#alert-rows")?.addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;
    const row = button.closest("tr"); const id = row?.dataset.alertId;
    if (!id) return;
    button.disabled = true;
    try {
      if (button.dataset.action === "confirm") {
        const order = await api(`/api/alerts/${id}/confirm`, {method:"POST"});
        row.querySelector(".alert-status").innerHTML = badge("confirmed");
        row.querySelector("td:last-child").textContent = `Work order #${order.work_order_id} · ${order.priority} · Due ${order.due_by}`;
        message(`Alert #${id} confirmed. Work order #${order.work_order_id} is due ${order.due_by}.`, "success");
      } else {
        const input = row.querySelector(".reason-input");
        const reason = input?.value.trim() || "";
        if (!reason) { message("Enter a reason before marking an alert as a false alarm.", "warning"); button.disabled = false; input?.focus(); return; }
        const result = await api(`/api/alerts/${id}/false-alarm`, {method:"POST", body:JSON.stringify({reason})});
        row.querySelector(".alert-status").innerHTML = badge(result.status);
        row.querySelector("td:last-child").textContent = `Reason: ${result.reason}`;
        message(`Alert #${id} marked as false alarm.`, "success");
      }
    } catch (e) { message(e.message, "danger"); button.disabled = false; }
  });

  async function loadDashboardAssets() {
    const ok = $("#count-ok");
    if (!ok) return;
    const messageBox = $("#dashboard-assets-message");
    try {
      const assets = await api("/api/assets");
      const counts = { ok: 0, watch: 0, silent: 0 };
      assets.forEach((asset) => {
        const status = String(asset.health || "silent").trim().toLowerCase().replaceAll("-", "_");
        if (status === "ok" || status === "healthy") counts.ok += 1;
        else if (status === "watch") counts.watch += 1;
        else if (status === "silent") counts.silent += 1;
      });
      $("#count-ok").textContent = counts.ok;
      $("#count-watch").textContent = counts.watch;
      $("#count-silent").textContent = counts.silent;
      if (messageBox) messageBox.textContent = assets.length ? `${assets.length} assets loaded.` : "No assets were returned by the API.";
    } catch (error) {
      if (messageBox) messageBox.textContent = `Unable to load asset health: ${error.message}`;
      ["#count-ok", "#count-watch", "#count-silent"].forEach((selector) => { $(selector).textContent = "—"; });
    }
  }

  async function loadDetectionSummary() {
    const detected = $("#detected-failures");
    if (!detected) return;
    const rows = $("#weekly-detection-rows");
    const messageBox = $("#detection-message");
    try {
      const summary = await api("/api/report/detection");
      $("#detected-failures").textContent = summary.detected_failures ?? summary.detected ?? 0;
      $("#total-failures").textContent = summary.total_failures ?? summary.failures ?? 0;
      $("#alerts-per-asset-week").textContent = summary.alerts_per_asset_per_week ?? 0;
      const weekly = Array.isArray(summary.weekly_breakdown) ? summary.weekly_breakdown : [];
      rows.innerHTML = weekly.length
        ? weekly.map((item) => `<tr><th scope="row">${escapeHtml(item.asset_id)}</th><td>${escapeHtml(item.week)}</td><td>${escapeHtml(item.count)}</td></tr>`).join("")
        : '<tr><td colspan="3">No weekly alert data available.</td></tr>';
      if (messageBox) messageBox.textContent = "Detection summary loaded successfully.";
    } catch (error) {
      rows.innerHTML = `<tr><td colspan="3">${escapeHtml(error.message)}</td></tr>`;
      if (messageBox) messageBox.textContent = `Unable to load detection summary: ${error.message}`;
      ["#detected-failures", "#total-failures", "#alerts-per-asset-week"].forEach((selector) => { $(selector).textContent = "—"; });
    }
  }

  async function loadDashboard() {
    await Promise.all([loadDashboardAssets(), loadDetectionSummary()]);
  }

  async function loadOrders() {
    const body = $("#work-order-rows"); if (!body) return;
    try {
      const orders = await api("/api/work-orders");
      body.innerHTML = orders.length ? orders.map(o => `<tr><th scope="row">#${o.work_order_id}</th><td>#${o.alert_id}</td><td>${escapeHtml(o.asset_id)}</td><td>${badge(o.priority)}</td><td>${escapeHtml(o.created_at)}</td><td>${escapeHtml(o.due_by)}</td><td>${badge(o.status)}</td></tr>`).join("") : '<tr><td colspan="7">No work orders found.</td></tr>';
    } catch(e) { body.innerHTML = `<tr><td colspan="7">${escapeHtml(e.message)}</td></tr>`; }
  }
  async function loadHealth() {
    const body = $("#health-rows"); if (!body) return;
    try {
      const [sensors, health] = await Promise.all([api("/api/sensors"), api("/api/health/sensors")]);
      const statusById = new Map(health.map(h => [h.sensor_id, h]));
      body.innerHTML = sensors.length ? sensors.map(s => {
        const h = statusById.get(s.sensor_id) || {};
        return `<tr><th scope="row">${escapeHtml(s.asset_id)}</th><td>${escapeHtml(s.sensor_id)}</td><td>${escapeHtml(s.sensor_type || s.indicator)}</td><td>${escapeHtml(h.last_reading_time || "No reading")}</td><td>${badge(h.status || "unknown")}</td></tr>`;
      }).join("") : '<tr><td colspan="5">No sensors found.</td></tr>';
    } catch(e) { body.innerHTML = `<tr><td colspan="5">${escapeHtml(e.message)}</td></tr>`; }
  }

  const savedTheme = localStorage.getItem("mfg-theme");
  if (savedTheme === "dark") document.documentElement.dataset.theme = "dark";
  const themeButton = $("#theme-toggle");
  const syncThemeButton = () => {
    const dark = document.documentElement.dataset.theme === "dark";
    if (themeButton) { themeButton.textContent = dark ? "Light mode" : "Dark mode"; themeButton.setAttribute("aria-pressed", String(dark)); }
  };
  themeButton?.addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    localStorage.setItem("mfg-theme", dark ? "dark" : "light"); syncThemeButton();
  });
  syncThemeButton();
  $("#refresh-assets")?.addEventListener("click", loadAssets);
  $("#alert-status")?.addEventListener("change", loadAlerts);
  $("#refresh-orders")?.addEventListener("click", loadOrders);
  $("#refresh-health")?.addEventListener("click", loadHealth);
  $("#refresh-dashboard")?.addEventListener("click", loadDashboard);
  $("#refresh-detection-summary")?.addEventListener("click", loadDetectionSummary);
  loadDashboard();
  loadAssets(); loadAlerts(); loadOrders(); loadHealth();
})();