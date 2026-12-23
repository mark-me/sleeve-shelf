// The help in the app's own theme. Runs in the head of a help page, before anything is shown: the
// documentation theme reads its choice from the browser's storage, so the app's is put there.
(function () {
  const APP_KEY = "sleeve-shelf-theme"; // as in theme.js
  const SYSTEM = "(prefers-color-scheme)";
  const CHOICES = {
    light: { index: 1, media: "(prefers-color-scheme: light)", scheme: "default" },
    dark: { index: 2, media: "(prefers-color-scheme: dark)", scheme: "slate" },
  };
  const FOLLOWING_THE_DEVICE = { index: 0, media: SYSTEM, scheme: "default" };

  function chosen() {
    try {
      return CHOICES[localStorage.getItem(APP_KEY)] || FOLLOWING_THE_DEVICE;
    } catch (error) {
      return FOLLOWING_THE_DEVICE;
    }
  }

  // __md_set is the documentation theme's own way to keep something for its site.
  const choice = chosen();
  window.__md_set("__palette", {
    index: choice.index,
    color: { media: choice.media, scheme: choice.scheme, primary: "indigo", accent: "indigo" },
  });

  // Switched in the app while the help stands open beside it: along at once.
  window.addEventListener("storage", function (event) {
    if (event.key !== APP_KEY) return;
    const option = document.getElementById("__palette_" + chosen().index);
    if (option) option.click();
  });
})();
