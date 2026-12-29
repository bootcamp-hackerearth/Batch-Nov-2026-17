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