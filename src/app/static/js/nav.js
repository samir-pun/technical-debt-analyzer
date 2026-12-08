// Mobile menu: open and close the primary links.

const toggle = document.getElementById("nav-toggle");
const links = document.getElementById("primary-links");

toggle.addEventListener("click", function () {
  const open = links.classList.toggle("open");
  toggle.setAttribute("aria-expanded", open ? "true" : "false");
});