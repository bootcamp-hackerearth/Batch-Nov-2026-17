document.addEventListener("DOMContentLoaded", () => {
    // Highlight the navigation link for the current page.
    const currentPath = window.location.pathname.replace(/\/+$/, "") || "/";

    document.querySelectorAll(".app-navbar .nav-link").forEach((link) => {
        const linkPath = new URL(link.href).pathname.replace(/\/+$/, "") || "/";

        if (linkPath === currentPath) {
            link.classList.add("active");
            link.setAttribute("aria-current", "page");
        }
    });
});

// Load asset data from the backend API
document.addEventListener("DOMContentLoaded", () => {
    const assetsTableBody = document.getElementById("assetsTableBody");

    if (assetsTableBody) {
        loadAssets();
    }
});

async function loadAssets() {
    const tableBody = document.getElementById("assetsTableBody");

    tableBody.innerHTML = `
        <tr>
            <td colspan="3" class="text-center">Loading assets...</td>
        </tr>
    `;

    try {
        const response = await fetch("/api/assets");

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const assets = await response.json();

        if (!assets.length) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="3" class="text-center">No assets found.</td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = assets.map((asset) => {
            const health = asset.health.toLowerCase();

            const badgeClass = {
                ok: "bg-success",
                watch: "bg-warning text-dark",
                silent: "bg-danger"
            }[health] || "bg-secondary";

            const healthIcon = {
                ok: "bi-check-circle-fill",
                watch: "bi-exclamation-triangle-fill",
                silent: "bi-exclamation-circle-fill"
            }[health] || "bi-info-circle-fill";

            return `
                <tr>
                    <td>${asset.asset_id}</td>
                    <td>${escapeAlertHTML(asset.name)}</td>
                    <td>
                        <span class="badge ${badgeClass}">
                            <i class="bi ${healthIcon} me-1"></i>
                            ${health.toUpperCase()}
                        </span>
                    </td>
                </tr>
            `;
        }).join("");

    } catch (error) {
        console.error("Asset loading error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="3" class="text-danger text-center">
                    Unable to load assets.
                </td>
            </tr>
        `;
    }
}


// Load alerts from the backend API
document.addEventListener("DOMContentLoaded", () => {
    const alertTableBody = document.getElementById("alertsTableBody");
    const alertStatusFilter = document.getElementById("alertStatusFilter");

    if (alertTableBody) {
        loadAlerts();

        alertStatusFilter?.addEventListener("change", () => {
            loadAlerts(alertStatusFilter.value);
        });

            // Handle alert confirmation
    alertTableBody.addEventListener("click", async (event) => {
        const confirmButton = event.target.closest(".confirm-alert-btn");

        if (!confirmButton) return;

        const alertId = confirmButton.dataset.alertId;

        const userConfirmed = window.confirm(
            `Are you sure you want to confirm Alert ${alertId}?`
        );

        if (!userConfirmed) return;

        const alertMessage = document.getElementById("alertMessage");

        try {
            const response = await fetch(`/api/alerts/${alertId}/confirm`, {
                method: "POST"
            });

            if (!response.ok) {
                throw new Error(`HTTP error: ${response.status}`);
            }

            alertMessage.textContent = `Alert ${alertId} confirmed successfully.`;
            alertMessage.className = "message-area text-success";

            loadAlerts(alertStatusFilter?.value || "open");

        } catch (error) {
            console.error("Alert confirmation error:", error);

            alertMessage.textContent = "Unable to confirm the alert. Please try again.";
            alertMessage.className = "message-area text-danger";
        }
    });
            // Handle false alarm
        alertTableBody.addEventListener("click", async (event) => {
            const falseAlarmButton = event.target.closest(".false-alarm-btn");

            if (!falseAlarmButton) return;

            const alertId = falseAlarmButton.dataset.alertId;

            const reason = window.prompt(
                `Enter the reason for marking Alert ${alertId} as a false alarm:`
            );

            if (reason === null) return;

            if (!reason.trim() || reason.trim().length > 200) {
                alert("Reason must contain 1 to 200 characters.");
                return;
            }

            const alertMessage = document.getElementById("alertMessage");

            try {
                const response = await fetch(
                    `/api/alerts/${alertId}/false-alarm`,
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            reason: reason.trim()
                        })
                    }
                );

                if (!response.ok) {
                    throw new Error(`HTTP error: ${response.status}`);
                }

                alertMessage.textContent =
                    `Alert ${alertId} marked as false alarm successfully.`;
                alertMessage.className = "message-area text-success";

                loadAlerts(alertStatusFilter?.value || "open");

            } catch (error) {
                console.error("False alarm error:", error);

                alertMessage.textContent =
                    "Unable to mark the alert as false alarm. Please try again.";
                alertMessage.className = "message-area text-danger";
            }
        });

    }
});

async function loadAlerts(status = "open") {
    const tableBody = document.getElementById("alertsTableBody");

    tableBody.innerHTML = `
        <tr>
            <td colspan="8" class="text-center">
                Loading alerts...
            </td>
        </tr>
    `;

    try {
        const url = status === "all"
            ? "/api/alerts"
            : `/api/alerts?status=${encodeURIComponent(status)}`;

        const response = await fetch(url);

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const alerts = await response.json();

        if (!alerts.length) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center">
                        No alerts found.
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = alerts.map((alert) => {
            const alertStatus = alert.status.toLowerCase();

            const badgeClass = {
                open: "bg-warning text-dark",
                confirmed: "bg-success",
                false_alarm: "bg-danger"
            }[alertStatus] || "bg-secondary";

            return `
                <tr>
                    <td>${escapeAlertHTML(alert.alert_id)}</td>
                    <td>${escapeAlertHTML(alert.asset_id)}</td>
                    <td>${escapeAlertHTML(alert.indicator)}</td>
                    <td>${escapeAlertHTML(alert.alert_type)}</td>
                    <td>${escapeAlertHTML(alert.first_reading_time)}</td>
                    <td>${escapeAlertHTML(alert.raised_at)}</td>
                    
                    <td>
                        <span class="badge ${badgeClass}">
                            ${escapeAlertHTML(alertStatus.toUpperCase())}
                        </span>
                    </td>
                    <td> ${
        alertStatus === "open"
            ? `
                <button
                    type="button"
                    class="btn btn-sm btn-primary confirm-alert-btn"
                    data-alert-id="${escapeAlertHTML(alert.alert_id)}">
                    Confirm
                </button>

                <button
                    type="button"
                    class="btn btn-sm btn-danger false-alarm-btn"
                    data-alert-id="${escapeAlertHTML(alert.alert_id)}">
                    False Alarm
                </button>
            `
            : "—"
    }</td>
                </tr>
            `;
        }).join("");

    } catch (error) {
        console.error("Alert loading error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="8" class="text-danger text-center">
                    Unable to load alerts. Please try again.
                </td>
            </tr>
        `;
    }
}

function escapeAlertHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, (character) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}


// Load Dashboard data
document.addEventListener("DOMContentLoaded", () => {
    const dashboard = document.getElementById("okAssetsCount");

    if (dashboard) {
        loadDashboardAssets();
        loadDashboardDetection();
    }
});

// Load Dashboard asset health counts
async function loadDashboardAssets() {
    try {
        const response = await fetch("/api/assets");

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const assets = await response.json();

        let okCount = 0;
        let watchCount = 0;
        let silentCount = 0;

        assets.forEach((asset) => {
            const health = asset.health.toLowerCase();

            if (health === "ok") {
                okCount++;
            } else if (health === "watch") {
                watchCount++;
            } else if (health === "silent") {
                silentCount++;
            }
        });

        document.getElementById("okAssetsCount").textContent = okCount;
        document.getElementById("watchAssetsCount").textContent = watchCount;
        document.getElementById("silentAssetsCount").textContent = silentCount;

    } catch (error) {
        console.error("Dashboard asset loading error:", error);

        document.getElementById("okAssetsCount").textContent = "Unavailable";
        document.getElementById("watchAssetsCount").textContent = "Unavailable";
        document.getElementById("silentAssetsCount").textContent = "Unavailable";
    }
}

// Load Dashboard detection summary
async function loadDashboardDetection() {
    try {
        const response = await fetch("/api/report/detection");

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const data = await response.json();

        document.getElementById("alertsPerAsset").textContent =
            Number(data.alerts_per_asset_per_week).toFixed(5);

        document.getElementById("detectedCount").textContent =
            data.detected;

        document.getElementById("failuresCount").textContent =
            data.failures;

    } catch (error) {
        console.error("Dashboard detection loading error:", error);

        document.getElementById("alertsPerAsset").textContent = "Unavailable";
        document.getElementById("detectedCount").textContent = "Unavailable";
        document.getElementById("failuresCount").textContent = "Unavailable";
    }
}


// Load Sensor Health data from the backend API
document.addEventListener("DOMContentLoaded", () => {
    const sensorHealthTableBody = document.getElementById(
        "sensorHealthTableBody"
    );

    if (sensorHealthTableBody) {
        loadSensorHealth();
    }
});

async function loadSensorHealth() {
    const tableBody = document.getElementById("sensorHealthTableBody");

    tableBody.innerHTML = `
        <tr>
            <td colspan="3" class="text-center">
                Loading sensor health data...
            </td>
        </tr>
    `;

    try {
        const response = await fetch("/api/health/sensors");

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const sensors = await response.json();

        if (!sensors.length) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="3" class="text-center">
                        No sensor health data found.
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = sensors.map((sensor) => {
            const status = sensor.status.toLowerCase();

            const badgeClass = {
                ok: "bg-success",
                watch: "bg-warning text-dark",
                silent: "bg-danger"
            }[status] || "bg-secondary";

            const healthIcon = {
                ok: "bi-check-circle-fill",
                watch: "bi-exclamation-triangle-fill",
                silent: "bi-exclamation-circle-fill"
            }[status] || "bi-info-circle-fill";

            return `
                <tr>
                    <td>${escapeAlertHTML(sensor.sensor_id)}</td>
                    <td>${escapeAlertHTML(sensor.last_reading_time)}</td>
                    <td>
                        <span class="badge ${badgeClass}">
                            <i class="bi ${healthIcon} me-1"></i>
                            ${escapeAlertHTML(status.toUpperCase())}
                        </span>
                    </td>
                </tr>
            `;
        }).join("");

    } catch (error) {
        console.error("Sensor health loading error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="3" class="text-danger text-center">
                    Unable to load sensor health data.
                </td>
            </tr>
        `;
    }
}

// Load Work Orders data from the backend API
document.addEventListener("DOMContentLoaded", () => {
    const workOrdersTableBody = document.getElementById(
        "workOrdersTableBody"
    );

    if (workOrdersTableBody) {
        loadWorkOrders();
    }
});

async function loadWorkOrders() {
    const tableBody = document.getElementById("workOrdersTableBody");

    tableBody.innerHTML = `
        <tr>
            <td colspan="7" class="text-center">
                Loading work orders...
            </td>
        </tr>
    `;

    try {
        const response = await fetch("/api/work-orders");

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`);
        }

        const workOrders = await response.json();

        if (!workOrders.length) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center">
                        No work orders found.
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = workOrders.map((order) => {
            const status = order.status.toLowerCase();

            const badgeClass = {
                open: "bg-warning text-dark",
                closed: "bg-success"
            }[status] || "bg-secondary";

            return `
                <tr>
                    <td>${escapeAlertHTML(order.work_order_id)}</td>
                    <td>${escapeAlertHTML(order.alert_id)}</td>
                    <td>${escapeAlertHTML(order.asset_id)}</td>
                    <td>${escapeAlertHTML(order.priority)}</td>
                    <td>${escapeAlertHTML(order.created_at)}</td>
                    <td>${escapeAlertHTML(order.due_by)}</td>
                    <td>
                        <span class="badge ${badgeClass}">
                            ${escapeAlertHTML(status.toUpperCase())}
                        </span>
                    </td>
                </tr>
            `;
        }).join("");

    } catch (error) {
        console.error("Work order loading error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="7" class="text-danger text-center">
                    Unable to load work orders.
                </td>
            </tr>
        `;
    }
}

