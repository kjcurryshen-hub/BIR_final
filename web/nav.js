// The top navigation bar (web/nav.html) shared by the search page and the chat page: the night-market theme button.
// The choice is kept in localStorage, so both pages show the same theme.
(() => {
  const button = document.getElementById("theme-toggle");
  if (!button) {
    // web/*.html are templates without data. Opened straight from the folder, go to the built preview instead.
    const built = { "chat.html": "BIR_Final_Chat.html", "places.html": "BIR_Final_Places.html" };
    if (location.protocol === "file:") location.replace(`../${built[location.pathname.split("/").pop()] || "BIR_Final_Preview.html"}`);
    return;
  }
  const apply = (night) => {
    document.documentElement.dataset.theme = night ? "night" : "day";
    button.setAttribute("aria-pressed", String(night));
  };
  let saved = null;
  try { saved = localStorage.getItem("bir-theme"); } catch { /* file:// or private mode */ }
  apply(saved === "night");
  button.addEventListener("click", () => {
    const night = document.documentElement.dataset.theme !== "night";
    apply(night);
    try { localStorage.setItem("bir-theme", night ? "night" : "day"); } catch { /* ignore */ }
  });
})();
