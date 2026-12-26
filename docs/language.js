function updateLanguage() {
  const preferJapanese = /^ja(?:-|$)/i.test(navigator.language);
  const japanese = location.hash === "#ja" || (location.hash !== "#en" && preferJapanese);
  document.documentElement.lang = japanese ? "ja" : "en";
}

updateLanguage();
window.addEventListener("hashchange", updateLanguage);

// Swap only the initial sample. Keep a visitor's own text when comparing fonts.
document.addEventListener("DOMContentLoaded", () => {
  const words = document.getElementById("words");
  const fields = document.querySelectorAll(".paper input");
  function showSample() {
    for (const field of fields) {
      if (field.value === field.defaultValue || field.value === field.dataset.words) {
        field.value = words.checked ? field.dataset.words : field.defaultValue;
      }
    }
  }
  if (new URLSearchParams(location.search).get("font") === "words") {
    words.checked = true;
  }
  showSample();
  document.querySelector(".families").addEventListener("change", showSample);
});
