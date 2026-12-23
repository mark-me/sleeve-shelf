// Light/dark theme: follows the device unless the user picked one on this device.
(function () {
  const STORAGE_KEY = "sleeve-shelf-theme";
  const system = window.matchMedia("(prefers-color-scheme: dark)");

  function stored() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch (error) {
      return null;
    }
  }

  function apply() {
    const theme = stored() || (system.matches ? "dark" : "light");
    show(theme);
  }

  // The browser's bar takes the colour of the menu along.
  function show(theme) {
    document.documentElement.setAttribute("data-bs-theme", theme);
    const bar = document.querySelector('meta[name="theme-color"]');
    if (bar) bar.content = bar.dataset[theme];
  }

  apply();
  system.addEventListener("change", apply);

  document.addEventListener("click", function (event) {
    if (!event.target.closest("[data-theme-toggle]")) return;
    const current = document.documentElement.getAttribute("data-bs-theme");
    try {
      localStorage.setItem(STORAGE_KEY, current === "dark" ? "light" : "dark");
    } catch (error) {
      // Without storage the choice only lasts for this page.
      show(current === "dark" ? "light" : "dark");
      return;
    }
    apply();
  });
})();
