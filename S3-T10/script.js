const form = document.getElementById("registration-form");

const successMessage = document.getElementById("success-message");

form.addEventListener("submit", function (event) {
    event.preventDefault();

    successMessage.classList.add("visible");
});

form.addEventListener("reset", function () {
    successMessage.classList.remove("visible");
});

form.addEventListener("input", function () {
    successMessage.classList.remove("visible");
});