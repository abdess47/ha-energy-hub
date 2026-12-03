// Theme switch (system → light → dark, same storage key as the showcase site), menu on small screens, back to top.
// The theme in use is always set on <html data-theme>: the stored choice, else the system's.
(() => {
  const root = document.documentElement;
  const metas = document.querySelectorAll('meta[name="theme-color"]');
  const toggle = document.getElementById("theme-toggle");
  const system = matchMedia("(prefers-color-scheme: dark)");
  const MODES = ["auto", "light", "dark"];
  const read = () => {
    try {
      const t = localStorage.getItem("theme");
      return t === "light" || t === "dark" ? t : "auto";
    } catch {
      return "auto";
    }
  };
  // Screenshots switch with the theme, like on the showcase site: light-*.png ↔ dark-*.png
  const shots = (theme) => {
    for (const img of document.querySelectorAll('img[src*="/screenshots/"]')) {
      img.src = img.src.replace(/\/screenshots\/(light|dark)-/, `/screenshots/${theme}-`);
    }
  };
  const apply = (mode) => {
    try {
      if (mode === "auto") localStorage.removeItem("theme");
      else localStorage.setItem("theme", mode);
    } catch {}
    const theme = mode === "auto" ? (system.matches ? "dark" : "light") : mode;
    root.dataset.theme = theme;
    for (const m of metas) m.content = theme === "dark" ? "#111315" : "#e9ecef";
    toggle.dataset.mode = mode;
    toggle.title = toggle.ariaLabel = `Theme: ${mode === "auto" ? "system" : mode}`;
    shots(theme);
  };
  apply(read());
  toggle.addEventListener("click", () => apply(MODES[(MODES.indexOf(read()) + 1) % MODES.length]));
  system.addEventListener("change", () => read() === "auto" && apply("auto"));

  const menu = document.getElementById("menu-toggle");
  const side = document.getElementById("side");
  menu.addEventListener("click", () => {
    const open = side.classList.toggle("open");
    menu.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("click", (ev) => {
    if (side.classList.contains("open") && !side.contains(ev.target) && !menu.contains(ev.target)) {
      side.classList.remove("open");
      menu.setAttribute("aria-expanded", "false");
    }
  });

  const up = document.getElementById("to-top");
  up.hidden = false;
  const show = () => up.classList.toggle("show", scrollY > innerHeight * 1.5);
  addEventListener("scroll", show, { passive: true });
  show();
  up.addEventListener("click", () => {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    scrollTo({ top: 0, behavior: still ? "auto" : "smooth" });
    document.getElementById("main").focus({ preventScroll: true });
  });
})();
