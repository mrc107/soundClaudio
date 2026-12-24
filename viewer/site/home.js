// The start page is none of the tabs: no tab is marked as the current one.
document.addEventListener("DOMContentLoaded", () => document.querySelectorAll(".sc-nav [aria-current]").forEach(t => t.removeAttribute("aria-current")));
