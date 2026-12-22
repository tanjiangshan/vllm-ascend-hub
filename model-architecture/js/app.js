/* Model Architecture shared JS: theme, progress, nav, copy, details, print, checklist. */
(function () {
  "use strict";

  /* ---------- Theme toggle ---------- */
  var THEME_KEY = "ma-theme";
  var root = document.documentElement;

  function getPreferredTheme() {
    var stored = localStorage.getItem(THEME_KEY);
    if (stored === "light" || stored === "dark") return stored;
    return "dark"; // default dark
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    localStorage.setItem(THEME_KEY, theme);
    var btn = document.querySelector(".tool-button.theme-toggle");
    if (btn) {
      btn.textContent = theme === "dark" ? "☀️ 浅色" : "🌙 暗色";
      btn.setAttribute("aria-label", theme === "dark" ? "切换到浅色主题" : "切换到暗色主题");
    }
  }

  function initTheme() {
    applyTheme(getPreferredTheme());
    var btn = document.querySelector(".tool-button.theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        var current = root.getAttribute("data-theme") || "dark";
        applyTheme(current === "dark" ? "light" : "dark");
      });
    }
  }

  /* ---------- Reading progress bar ---------- */
  function initProgress() {
    var bar = document.querySelector(".progress span");
    if (!bar) return;
    function update() {
      var scrollTop = window.scrollY || document.documentElement.scrollTop;
      var docHeight = document.documentElement.scrollHeight - window.innerHeight;
      var pct = docHeight > 0 ? Math.min(100, (scrollTop / docHeight) * 100) : 0;
      bar.style.width = pct + "%";
    }
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  /* ---------- Sidebar active page highlight ---------- */
  function initSidebarHighlight() {
    var path = window.location.pathname;
    var filename = path.substring(path.lastIndexOf("/") + 1) || "index.html";
    var links = document.querySelectorAll(".chapter-nav a");
    links.forEach(function (a) {
      var href = a.getAttribute("href");
      if (!href) return;
      var linkFile = href.substring(href.lastIndexOf("/") + 1);
      if (linkFile === filename) {
        a.classList.add("active");
        a.setAttribute("aria-current", "page");
      } else {
        a.classList.remove("active");
        a.removeAttribute("aria-current");
      }
    });
  }

  /* ---------- Mobile navigation ---------- */
  function initMobileNav() {
    var menuBtn = document.querySelector(".mobile-menu");
    var mobileNav = document.querySelector(".mobile-nav");
    if (!menuBtn || !mobileNav) return;

    menuBtn.addEventListener("click", function () {
      var isHidden = mobileNav.hasAttribute("hidden");
      if (isHidden) {
        mobileNav.removeAttribute("hidden");
        menuBtn.setAttribute("aria-expanded", "true");
      } else {
        mobileNav.setAttribute("hidden", "");
        menuBtn.setAttribute("aria-expanded", "false");
      }
    });

    var select = mobileNav.querySelector("select");
    if (select) {
      select.addEventListener("change", function () {
        var url = select.value;
        if (url) window.location.href = url;
      });
      // Set current page as selected
      var path = window.location.pathname;
      var filename = path.substring(path.lastIndexOf("/") + 1) || "index.html";
      for (var i = 0; i < select.options.length; i++) {
        var optVal = select.options[i].value;
        var optFile = optVal.substring(optVal.lastIndexOf("/") + 1);
        if (optFile === filename) {
          select.selectedIndex = i;
          break;
        }
      }
    }
  }

  /* ---------- Code copy buttons ---------- */
  function initCopyButtons() {
    var pres = document.querySelectorAll("pre");
    pres.forEach(function (pre) {
      // Skip if button already exists
      if (pre.querySelector(".copy-code")) return;
      var btn = document.createElement("button");
      btn.className = "copy-code";
      btn.textContent = "复制";
      btn.setAttribute("aria-label", "复制代码");
      btn.addEventListener("click", function () {
        var code = pre.querySelector("code");
        var text = code ? code.textContent : pre.textContent;
        // Remove the button text from copied content
        text = text.replace(/^复制\n?/, "");
        navigator.clipboard.writeText(text).then(function () {
          btn.textContent = "已复制";
          setTimeout(function () { btn.textContent = "复制"; }, 2000);
        }).catch(function () {
          // Fallback
          var ta = document.createElement("textarea");
          ta.value = text;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          btn.textContent = "已复制";
          setTimeout(function () { btn.textContent = "复制"; }, 2000);
        });
      });
      pre.style.position = "relative";
      pre.appendChild(btn);
    });
  }

  /* ---------- Details expand/collapse ---------- */
  function initDetails() {
    // Expand/collapse all buttons (optional, if present)
    var expandBtn = document.querySelector(".tool-button.expand-all");
    var collapseBtn = document.querySelector(".tool-button.collapse-all");
    if (expandBtn) {
      expandBtn.addEventListener("click", function () {
        document.querySelectorAll("details").forEach(function (d) { d.open = true; });
      });
    }
    if (collapseBtn) {
      collapseBtn.addEventListener("click", function () {
        document.querySelectorAll("details").forEach(function (d) { d.open = false; });
      });
    }
  }

  /* ---------- Print (expand all details) ---------- */
  function initPrint() {
    var printBtn = document.querySelector(".tool-button.print-btn");
    if (printBtn) {
      printBtn.addEventListener("click", function () {
        // Expand all details before printing
        var details = document.querySelectorAll("details");
        var states = [];
        details.forEach(function (d, i) {
          states[i] = d.open;
          d.open = true;
        });
        window.print();
        // Restore states after print dialog closes
        setTimeout(function () {
          details.forEach(function (d, i) { d.open = states[i]; });
        }, 500);
      });
    }

    // Also handle browser print via beforeprint/afterprint
    window.addEventListener("beforeprint", function () {
      document.querySelectorAll("details").forEach(function (d) {
        d.setAttribute("data-was-open", d.open ? "1" : "");
        d.open = true;
      });
    });
    window.addEventListener("afterprint", function () {
      document.querySelectorAll("details").forEach(function (d) {
        if (!d.getAttribute("data-was-open")) d.open = false;
        d.removeAttribute("data-was-open");
      });
    });
  }

  /* ---------- Checklist interaction ---------- */
  function initChecklist() {
    var items = document.querySelectorAll(".checklist input[type='checkbox']");
    items.forEach(function (cb) {
      cb.addEventListener("change", function () {
        var label = cb.nextElementSibling;
        if (label && label.tagName === "LABEL") {
          // CSS handles the strikethrough via :checked + label
        }
      });
    });
  }

  /* ---------- Init all ---------- */
  function init() {
    initTheme();
    initProgress();
    initSidebarHighlight();
    initMobileNav();
    initCopyButtons();
    initDetails();
    initPrint();
    initChecklist();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
