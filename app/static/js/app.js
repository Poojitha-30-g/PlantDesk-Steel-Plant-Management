document.addEventListener("DOMContentLoaded", () => {
    // Keep the small interface helpers in one place.
    const tables = document.querySelectorAll("table");

    tables.forEach((table) => {
        table.setAttribute("aria-label", table.closest(".surface, .panel")?.querySelector("h2")?.textContent || "Project data");
    });
});
