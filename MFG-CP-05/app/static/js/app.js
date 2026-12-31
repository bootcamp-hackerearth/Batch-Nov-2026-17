/*
 * MFG-CP-05 - Frontend JavaScript
 *
 * This file connects the pages to the Flask API.
 * Each page uses only the function that matches its table or dashboard.
 */

(function () {
    "use strict";

    // Find one HTML element using its CSS selector.
    function getElement(selector) {
        return document.querySelector(selector);
    }

    // Show a message at the top of the page.
    function showMessage(text, type) {
        var messageBox = getElement("#page-message");

        if (!messageBox) {
            return;
        }

        messageBox.textContent = text;
        messageBox.className = "alert alert-" + (type || "info");
    }

    // Escape API values before adding them to HTML.
    // This prevents values from being treated as HTML or JavaScript.
    function escapeHtml(value) {
        if (value === null || value === undefined || value === "") {
            return "—";
        }

        return String(value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
    }

    // Send a request to the Flask API and return its JSON response.
    async function callApi(url, options) {
        options = options || {};

        var headers = {
            "Accept": "application/json"
        };

        if (options.body) {
            headers["Content-Type"] = "application/json";
        }

        var response = await fetch(url, {
            method: options.method || "GET",
            headers: headers,
            body: options.body
        });

        var data = {};

        try {
            data = await response.json();
        } catch (error) {
            data = {};
        }

        if (!response.ok) {
            var errorMessage = data.message || data.error || "Request failed: " + response.status;
            throw new Error(errorMessage);
        }

        return data;
    }

    // Create the status badge used in asset, alert, sensor and work-order tables.
    function createStatusBadge(value) {
        var status = String(value || "unknown").toLowerCase().replace(/_/g, "-");

        var icons = {
            "ok": "bi-check-circle-fill",
            "healthy": "bi-check-circle-fill",
            "confirmed": "bi-check-circle-fill",
            "closed": "bi-check-circle-fill",
            "watch": "bi-exclamation-triangle-fill",
            "open": "bi-exclamation-circle-fill",
            "silent": "bi-slash-circle-fill",
            "false-alarm": "bi-x-circle-fill",
            "unknown": "bi-question-circle-fill"
        };

        var icon = icons[status] || "bi-info-circle-fill";
        var label = value || "Unknown";

        return '<span class="status-badge status-' + escapeHtml(status) + '">' +
            '<i class="bi ' + icon + ' health-badge-icon" aria-hidden="true"></i>' +
            escapeHtml(label) +
            '</span>';
    }

    // Read one indicator value from an asset returned by the API.
    function getIndicatorValue(asset, indicatorName) {
        var indicator = asset.indicators && asset.indicators[indicatorName];

        if (!indicator) {
            return "—";
        }

        return escapeHtml(indicator.value) + " " + escapeHtml(indicator.unit);
    }

    // ------------------------------------------------------------
    // ASSET PAGE
    // ------------------------------------------------------------

    async function loadAssets() {
        var tableBody = getElement("#asset-rows");

        if (!tableBody) {
            return;
        }

        try {
            var assets = await callApi("/api/assets");

            if (assets.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="8">No assets found.</td></tr>';
                return;
            }

            var rows = assets.map(function (asset) {
                return '<tr>' +
                    '<th scope="row"><strong>' + escapeHtml(asset.name) + '</strong>' +
                    '<small class="d-block text-muted">' + escapeHtml(asset.asset_id) + '</small></th>' +
                    '<td>' + escapeHtml(asset.asset_class) + '</td>' +
                    '<td>' + escapeHtml(asset.criticality) + '</td>' +
                    '<td>' + escapeHtml(asset.zone) + '</td>' +
                    '<td>' + getIndicatorValue(asset, "vibration_rms") + '</td>' +
                    '<td>' + getIndicatorValue(asset, "temperature") + '</td>' +
                    '<td>' + getIndicatorValue(asset, "current") + '</td>' +
                    '<td>' + createStatusBadge(asset.health) + '</td>' +
                    '</tr>';
            });

            tableBody.innerHTML = rows.join("");
        } catch (error) {
            tableBody.innerHTML = '<tr><td colspan="8">' + escapeHtml(error.message) + '</td></tr>';
        }
    }

    // ------------------------------------------------------------
    // ALERT PAGE
    // ------------------------------------------------------------

    async function loadAlerts() {
        var tableBody = getElement("#alert-rows");

        if (!tableBody) {
            return;
        }

        var statusFilter = getElement("#alert-status");
        var selectedStatus = statusFilter ? statusFilter.value : "open";

        try {
            var alerts = await callApi("/api/alerts?status=" + encodeURIComponent(selectedStatus));

            if (alerts.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="7">No alerts for this status.</td></tr>';
                return;
            }

            var rows = alerts.map(function (alert) {
                var actionCell;

                if (alert.status === "open") {
                    actionCell =
                        '<div class="action-stack">' +
                        '<button class="btn btn-sm btn-primary" data-action="confirm" type="button">Confirm</button>' +
                        '<label class="visually-hidden" for="reason-' + alert.alert_id + '">False alarm reason for alert ' + alert.alert_id + '</label>' +
                        '<input class="form-control form-control-sm reason-input" id="reason-' + alert.alert_id + '" maxlength="200" placeholder="Reason required" required aria-required="true">' +
                        '<button class="btn btn-sm btn-outline-danger" data-action="false-alarm" type="button">False alarm</button>' +
                        '</div>';
                } else {
                    actionCell = "Work order: " + escapeHtml(alert.work_order_id || "—");
                }

                return '<tr data-alert-id="' + alert.alert_id + '">' +
                    '<th scope="row">#' + alert.alert_id + '</th>' +
                    '<td>' + escapeHtml(alert.asset_id) + '</td>' +
                    '<td>' + escapeHtml(alert.indicator) + '</td>' +
                    '<td>' + escapeHtml(alert.alert_type) + '</td>' +
                    '<td>' + escapeHtml(alert.raised_at) + '</td>' +
                    '<td class="alert-status">' + createStatusBadge(alert.status) + '</td>' +
                    '<td>' + actionCell + '</td>' +
                    '</tr>';
            });

            tableBody.innerHTML = rows.join("");
        } catch (error) {
            tableBody.innerHTML = '<tr><td colspan="7">' + escapeHtml(error.message) + '</td></tr>';
        }
    }

    // Remove the invalid state when the user starts entering a reason.
    var alertTable = getElement("#alert-rows");

    if (alertTable) {
        alertTable.addEventListener("input", function (event) {
            if (event.target.matches(".reason-input") && event.target.value.trim() !== "") {
                event.target.removeAttribute("aria-invalid");
            }
        });

        // One click listener handles buttons in all alert rows.
        alertTable.addEventListener("click", async function (event) {
            var button = event.target.closest("button[data-action]");

            if (!button) {
                return;
            }

            var row = button.closest("tr");
            var alertId = row ? row.dataset.alertId : "";

            if (!alertId) {
                return;
            }

            button.disabled = true;

            try {
                if (button.dataset.action === "confirm") {
                    await confirmAlert(alertId, row);
                } else if (button.dataset.action === "false-alarm") {
                    await markFalseAlarm(alertId, row, button);
                }
            } catch (error) {
                showMessage(error.message, "danger");
                button.disabled = false;
            }
        });
    }

    // Confirm an alert. The API creates a work order for the confirmed alert.
    async function confirmAlert(alertId, row) {
        var workOrder = await callApi("/api/alerts/" + alertId + "/confirm", {
            method: "POST"
        });

        row.querySelector(".alert-status").innerHTML = createStatusBadge("confirmed");
        row.querySelector("td:last-child").textContent =
            "Work order #" + workOrder.work_order_id +
            " · " + workOrder.priority +
            " · Due " + workOrder.due_by;

        showMessage(
            "Alert #" + alertId + " confirmed. Work order #" + workOrder.work_order_id +
            " is due " + workOrder.due_by + ".",
            "success"
        );
    }

    // Mark an alert as a false alarm. A reason must be entered first.
    async function markFalseAlarm(alertId, row, button) {
        var reasonInput = row.querySelector(".reason-input");
        var reason = reasonInput ? reasonInput.value.trim() : "";

        if (reason === "") {
            showMessage("Enter a reason before marking an alert as a false alarm.", "warning");

            if (reasonInput) {
                reasonInput.setAttribute("aria-invalid", "true");
                reasonInput.focus();
            }

            button.disabled = false;
            return;
        }

        var result = await callApi("/api/alerts/" + alertId + "/false-alarm", {
            method: "POST",
            body: JSON.stringify({ reason: reason })
        });

        row.querySelector(".alert-status").innerHTML = createStatusBadge(result.status);
        row.querySelector("td:last-child").textContent = "Reason: " + result.reason;

        showMessage("Alert #" + alertId + " marked as false alarm.", "success");
    }

    // ------------------------------------------------------------
    // DASHBOARD
    // ------------------------------------------------------------

    async function loadDashboardAssets() {
        var okCount = getElement("#count-ok");

        if (!okCount) {
            return true;
        }

        var messageBox = getElement("#dashboard-assets-message");

        try {
            var assets = await callApi("/api/assets");
            var counts = { ok: 0, watch: 0, silent: 0 };

            assets.forEach(function (asset) {
                var health = String(asset.health || "silent").trim().toLowerCase().replace(/-/g, "_");

                if (health === "ok" || health === "healthy") {
                    counts.ok += 1;
                } else if (health === "watch") {
                    counts.watch += 1;
                } else if (health === "silent") {
                    counts.silent += 1;
                }
            });

            getElement("#count-ok").textContent = counts.ok;
            getElement("#count-watch").textContent = counts.watch;
            getElement("#count-silent").textContent = counts.silent;

            if (messageBox) {
                messageBox.textContent = assets.length + " assets loaded.";
            }

            return true;
        } catch (error) {
            if (messageBox) {
                messageBox.textContent = "Unable to load asset health: " + error.message;
            }

            getElement("#count-ok").textContent = "—";
            getElement("#count-watch").textContent = "—";
            getElement("#count-silent").textContent = "—";

            return false;
        }
    }

    async function loadDetectionSummary() {
        var detectedCount = getElement("#detected-failures");

        if (!detectedCount) {
            return true;
        }

        var tableBody = getElement("#weekly-detection-rows");
        var messageBox = getElement("#detection-message");

        try {
            var summary = await callApi("/api/report/detection");

            getElement("#detected-failures").textContent =
                summary.detected_failures || summary.detected || 0;
            getElement("#total-failures").textContent =
                summary.total_failures || summary.failures || 0;
            getElement("#alerts-per-asset-week").textContent =
                summary.alerts_per_asset_per_week || 0;

            var weeklyData = Array.isArray(summary.weekly_breakdown)
                ? summary.weekly_breakdown
                : [];

            if (weeklyData.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="3">No weekly alert data available.</td></tr>';
            } else {
                var rows = weeklyData.map(function (item) {
                    return '<tr>' +
                        '<th scope="row">' + escapeHtml(item.asset_id) + '</th>' +
                        '<td>' + escapeHtml(item.week) + '</td>' +
                        '<td>' + escapeHtml(item.count) + '</td>' +
                        '</tr>';
                });

                tableBody.innerHTML = rows.join("");
            }

            if (messageBox) {
                messageBox.textContent = "Detection summary loaded successfully.";
            }

            return true;
        } catch (error) {
            tableBody.innerHTML = '<tr><td colspan="3">' + escapeHtml(error.message) + '</td></tr>';

            if (messageBox) {
                messageBox.textContent = "Unable to load detection summary: " + error.message;
            }

            getElement("#detected-failures").textContent = "—";
            getElement("#total-failures").textContent = "—";
            getElement("#alerts-per-asset-week").textContent = "—";

            return false;
        }
    }

    async function loadDashboard() {
        var results = await Promise.all([
            loadDashboardAssets(),
            loadDetectionSummary()
        ]);

        var successMessage = getElement("#dashboard-success");

        if (successMessage) {
            successMessage.classList.toggle("d-none", !results.every(Boolean));
        }
    }

    // ------------------------------------------------------------
    // WORK ORDERS AND SENSOR HEALTH
    // ------------------------------------------------------------

    async function loadWorkOrders() {
        var tableBody = getElement("#work-order-rows");

        if (!tableBody) {
            return;
        }

        try {
            var workOrders = await callApi("/api/work-orders");

            if (workOrders.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="7">No work orders found.</td></tr>';
                return;
            }

            var rows = workOrders.map(function (order) {
                return '<tr>' +
                    '<th scope="row">#' + order.work_order_id + '</th>' +
                    '<td>#' + order.alert_id + '</td>' +
                    '<td>' + escapeHtml(order.asset_id) + '</td>' +
                    '<td>' + createStatusBadge(order.priority) + '</td>' +
                    '<td>' + escapeHtml(order.created_at) + '</td>' +
                    '<td>' + escapeHtml(order.due_by) + '</td>' +
                    '<td>' + createStatusBadge(order.status) + '</td>' +
                    '</tr>';
            });

            tableBody.innerHTML = rows.join("");
        } catch (error) {
            tableBody.innerHTML = '<tr><td colspan="7">' + escapeHtml(error.message) + '</td></tr>';
        }
    }

    async function loadSensorHealth() {
        var tableBody = getElement("#health-rows");

        if (!tableBody) {
            return;
        }

        try {
            // Both API requests are made together because the page needs both results.
            var results = await Promise.all([
                callApi("/api/sensors"),
                callApi("/api/health/sensors")
            ]);

            var sensors = results[0];
            var healthRecords = results[1];
            var healthBySensorId = new Map();

            healthRecords.forEach(function (record) {
                healthBySensorId.set(record.sensor_id, record);
            });

            if (sensors.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="5">No sensors found.</td></tr>';
                return;
            }

            var rows = sensors.map(function (sensor) {
                var health = healthBySensorId.get(sensor.sensor_id) || {};

                return '<tr>' +
                    '<th scope="row">' + escapeHtml(sensor.asset_id) + '</th>' +
                    '<td>' + escapeHtml(sensor.sensor_id) + '</td>' +
                    '<td>' + escapeHtml(sensor.sensor_type || sensor.indicator) + '</td>' +
                    '<td>' + escapeHtml(health.last_reading_time || "No reading") + '</td>' +
                    '<td>' + createStatusBadge(health.status || "unknown") + '</td>' +
                    '</tr>';
            });

            tableBody.innerHTML = rows.join("");
        } catch (error) {
            tableBody.innerHTML = '<tr><td colspan="5">' + escapeHtml(error.message) + '</td></tr>';
        }
    }
      function setupRefreshButtons() {
        var refreshAssetsButton = getElement("#refresh-assets");
        var refreshOrdersButton = getElement("#refresh-orders");
        var refreshHealthButton = getElement("#refresh-health");
        var refreshDashboardButton = getElement("#refresh-dashboard");
        var refreshDetectionButton = getElement("#refresh-detection-summary");
        var alertStatusFilter = getElement("#alert-status");

        if (refreshAssetsButton) {
            refreshAssetsButton.addEventListener("click", loadAssets);
        }

        if (refreshOrdersButton) {
            refreshOrdersButton.addEventListener("click", loadWorkOrders);
        }

        if (refreshHealthButton) {
            refreshHealthButton.addEventListener("click", loadSensorHealth);
        }

        if (refreshDashboardButton) {
            refreshDashboardButton.addEventListener("click", loadDashboard);
        }

        if (refreshDetectionButton) {
            refreshDetectionButton.addEventListener("click", loadDetectionSummary);
        }

        if (alertStatusFilter) {
            alertStatusFilter.addEventListener("change", loadAlerts);
        }
    }

    // Start the page features when the script loads.
    
    setupRefreshButtons();

    loadDashboard();
    loadAssets();
    loadAlerts();
    loadWorkOrders();
    loadSensorHealth();
})();
