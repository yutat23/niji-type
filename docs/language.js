function updateLanguage() {
  const preferJapanese = /^ja(?:-|$)/i.test(navigator.language);
  const japanese = location.hash === "#ja" || (location.hash !== "#en" && preferJapanese);
  document.documentElement.lang = japanese ? "ja" : "en";
}

updateLanguage();
window.addEventListener("hashchange", updateLanguage);
