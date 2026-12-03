// The guide's little behaviours: theme switch (system, light, dark — as on the showcase site), pages menu on
// narrow screens, back to top, copy buttons of the code blocks.
(() => {
  const root = document.documentElement;
  const toggle = document.getElementById("theme-toggle");
  const metas = document.querySelectorAll('meta[name="theme-color"]');
  const MODES = ["auto", "light", "dark"];
  const LABEL = { auto: "system", light: "light", dark: "dark" };
  const system = matchMedia("(prefers-color-scheme: dark)");
  const read = () => {
    try {
      const t = localStorage.getItem("theme");
      return t === "light" || t === "dark" ? t : "auto";
    } catch {
      return "auto";
    }
  };
  const apply = (mode) => {
    try {
      if (mode === "auto") localStorage.removeItem("theme");
      else localStorage.setItem("theme", mode);
    } catch {}
    root.dataset.theme = mode === "auto" ? (system.matches ? "dark" : "light") : mode;
    for (const m of metas) {
      const isDark = (m.getAttribute("media") || "").includes("dark");
      m.content = mode === "dark" || (mode === "auto" && isDark) ? "#111315" : "#e9ecef";
    }
    toggle.dataset.mode = mode;
    toggle.setAttribute("aria-label", `Theme: ${LABEL[mode]}`);
    toggle.title = `Theme: ${LABEL[mode]}`;
  };
  apply(read());
  toggle.addEventListener("click", () => apply(MODES[(MODES.indexOf(read()) + 1) % MODES.length]));
  // On "system", follow the system theme when it changes
  system.addEventListener("change", () => read() === "auto" && apply("auto"));

  const menu = document.getElementById("menu-btn");
  const side = document.getElementById("side");
  menu.addEventListener("click", () => {
    const open = side.classList.toggle("open");
    menu.setAttribute("aria-expanded", String(open));
  });

  const up = document.getElementById("to-top");
  const show = () => up.classList.toggle("show", scrollY > innerHeight * 1.5);
  addEventListener("scroll", show, { passive: true });
  show();
  up.addEventListener("click", () => {
    scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    document.getElementById("main").focus({ preventScroll: true });
  });

  for (const btn of document.querySelectorAll(".code-block .copy")) {
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(btn.parentElement.querySelector("code").textContent);
        btn.classList.add("done");
        setTimeout(() => btn.classList.remove("done"), 1500);
      } catch {}
    });
  }
})();
