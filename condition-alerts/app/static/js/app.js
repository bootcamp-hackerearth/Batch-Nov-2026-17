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