const themeToggle = document.getElementById("theme-toggle");

themeToggle.addEventListener("click", function () {

    const isDark = document.body.classList.toggle("dark-theme");

    themeToggle.setAttribute("aria-pressed", isDark);

});