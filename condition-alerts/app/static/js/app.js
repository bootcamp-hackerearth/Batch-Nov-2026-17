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

            return `
                <tr>
                    <td>${asset.asset_id}</td>
                    <td>—</td>
                    <td>
                        <span class="badge ${badgeClass}">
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
                    <td>—</td>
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
