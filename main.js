// Custom JS for CampusEventHub
document.addEventListener("DOMContentLoaded", () => {

    // Validate login form fields (simple front-end validation)
    const loginForm = document.querySelector("#loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", (e) => {
            const username = document.querySelector("#username").value.trim();
            const password = document.querySelector("#password").value.trim();

            if (!username || !password) {
                e.preventDefault();
                alert("Please enter both username and password!");
            }
        });
    }

    // Confirm before approving an event
    const approveButtons = document.querySelectorAll(".approve-btn");
    approveButtons.forEach(btn => {
        btn.addEventListener("click", (e) => {
            const eventName = btn.dataset.eventName || "this event";
            const confirmApprove = confirm(
                `Are you sure you want to approve the event: ${eventName}?`
            );
            if (!confirmApprove) {
                e.preventDefault();
            }
        });
    });

    // Confirm before rejecting an event
    const deleteButtons = document.querySelectorAll(".delete-btn");
    deleteButtons.forEach(btn => {
        btn.addEventListener("click", (e) => {
            const eventName = btn.dataset.eventName || "this event";
            const confirmDelete = confirm(
                `Are you sure you want to reject the event: ${eventName}?`
            );
            if (!confirmDelete) {
                e.preventDefault();
            }
        });
    });

});