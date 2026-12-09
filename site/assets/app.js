/* Khai Trí — điều khiển đọc. Không phụ thuộc thư viện. */
(() => {
  const root = document.documentElement;
  const THEME_KEY = "kt-theme";
  const FONT_KEY = "kt-font";
  const SIZES = [17, 18, 19, 20, 21, 23, 25];

  const read = (key, fallback) => {
    try {
      return localStorage.getItem(key) ?? fallback;
    } catch (e) {
      return fallback;
    }
  };
  const write = (key, value) => {
    try {
      localStorage.setItem(key, value);
    } catch (e) {}
  };

  let sizeIndex = Number(read(FONT_KEY, "2"));
  if (!Number.isFinite(sizeIndex) || sizeIndex < 0 || sizeIndex >= SIZES.length) sizeIndex = 2;

  const applyFont = () => {
    root.style.setProperty("--reading-size", SIZES[sizeIndex] + "px");
    write(FONT_KEY, String(sizeIndex));
  };

  const setTheme = (theme) => {
    root.dataset.theme = theme;
    write(THEME_KEY, theme);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#131110" : "#F7F2E8");
  };

  applyFont();
  if (!root.dataset.theme) {
    setTheme(matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }

  const drawer = document.getElementById("toc");
  const setDrawer = (open) => {
    if (!drawer) return;
    drawer.hidden = !open;
    document.querySelectorAll('[data-act="toc"]').forEach((b) =>
      b.setAttribute("aria-expanded", open ? "true" : "false")
    );
  };

  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-act]");
    if (!button) return;
    const act = button.dataset.act;
    if (act === "font-up") {
      sizeIndex = Math.min(SIZES.length - 1, sizeIndex + 1);
      applyFont();
    } else if (act === "font-down") {
      sizeIndex = Math.max(0, sizeIndex - 1);
      applyFont();
    } else if (act === "theme") {
      setTheme(root.dataset.theme === "dark" ? "light" : "dark");
    } else if (act === "toc") {
      setDrawer(drawer ? drawer.hidden : false);
    } else if (act === "toc-close") {
      setDrawer(false);
    }
  });

  if (drawer) {
    drawer.addEventListener("click", (event) => {
      if (event.target.closest("a")) setDrawer(false);
    });
  }

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setDrawer(false);
  });

  const bar = document.querySelector(".reader-progress span");
  if (bar) {
    const update = () => {
      const doc = document.documentElement;
      const max = doc.scrollHeight - doc.clientHeight;
      const pct = max > 0 ? Math.min(100, (doc.scrollTop / max) * 100) : 0;
      bar.style.width = pct.toFixed(1) + "%";
    };
    addEventListener("scroll", update, { passive: true });
    addEventListener("resize", update);
    update();
  }
})();
