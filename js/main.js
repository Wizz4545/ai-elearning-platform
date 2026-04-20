document.addEventListener("DOMContentLoaded", function () {

    const loginForm = document.getElementById("loginForm");

    loginForm.addEventListener("submit", function (event) {
        event.preventDefault(); // stop page refresh

        // Simulate successful login
        window.location.href = "dashboard.html";
    });

});
