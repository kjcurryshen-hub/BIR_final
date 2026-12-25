// The top navigation bar (web/nav.html) shared by the search page and the chat page: the night-market theme button.
// The choice is kept in localStorage, so both pages show the same theme.
(() => {
  const button = document.getElementById("theme-toggle");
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
