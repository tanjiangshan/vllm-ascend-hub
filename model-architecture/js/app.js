/* Model Architecture Atlas: dependency-free rendering, navigation and interactions. */
(function () {
  "use strict";
  var data = window.ARCH_DATA || {};
  var chapters = Array.from(document.querySelectorAll("main > .chapter"));
  var navLinks = Array.from(document.querySelectorAll(".chapter-nav a"));

  function esc(value) {
    return String(value).replace(/[&<>'"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[c];
    });
  }
  function byId(id) { return document.getElementById(id); }

  // --- Theme toggle ---
  function setupThemeToggle() {
    var button = document.querySelector("[data-theme-toggle]");
    if (!button) return;
    function sync() {
      var dark = document.documentElement.getAttribute("data-theme") === "dark";
      button.textContent = dark ? "切换浅色" : "切换暗色";
      button.setAttribute("aria-pressed", String(dark));
      button.setAttribute("aria-label", dark ? "切换到浅色主题" : "切换到暗色主题");
    }
    button.addEventListener("click", function () {
      var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      sync();
    });
    sync();
  }

  // --- Reading progress ---
  function setupProgress() {
    var bar = document.querySelector(".progress span");
    var status = document.querySelector(".reading-status");
    if (!bar) return;
    function update() {
      var scrollTop = window.scrollY;
      var docHeight = document.documentElement.scrollHeight - window.innerHeight;
      var pct = docHeight > 0 ? Math.min(100, Math.round((scrollTop / docHeight) * 100)) : 0;
      bar.style.width = pct + "%";
      if (status) status.textContent = "阅读进度 " + pct + "%";
    }
    window.addEventListener("scroll", update, { passive: true });
    update();
  }

  // --- Chapter navigation highlight ---
  function setupNavHighlight() {
    if (!chapters.length || !navLinks.length) return;
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var id = entry.target.id;
          navLinks.forEach(function (link) {
            link.classList.toggle("active", link.getAttribute("href") === "#" + id);
          });
        }
      });
    }, { rootMargin: "-20% 0px -60% 0px" });
    chapters.forEach(function (ch) { observer.observe(ch); });
  }

  // --- Mobile nav ---
  function setupMobileNav() {
    var select = byId("mobileChapterSelect");
    if (!select) return;
    chapters.forEach(function (ch) {
      var title = ch.querySelector("h2");
      if (title) {
        var opt = document.createElement("option");
        opt.value = ch.id;
        opt.textContent = title.textContent;
        select.appendChild(opt);
      }
    });
    select.addEventListener("change", function () {
      var target = byId(select.value);
      if (target) target.scrollIntoView({ behavior: "smooth" });
    });
  }

  // --- Code copy ---
  function setupCodeCopy() {
    document.querySelectorAll("pre").forEach(function (pre) {
      var btn = document.createElement("button");
      btn.className = "copy-code";
      btn.textContent = "复制";
      btn.addEventListener("click", function () {
        var code = pre.querySelector("code") || pre;
        navigator.clipboard.writeText(code.textContent).then(function () {
          btn.textContent = "已复制";
          setTimeout(function () { btn.textContent = "复制"; }, 1500);
        });
      });
      pre.appendChild(btn);
    });
  }

  // --- Expand/collapse details ---
  function setupExpandDetails() {
    var btn = document.querySelector("[data-expand-details]");
    if (!btn) return;
    var expanded = false;
    btn.addEventListener("click", function () {
      expanded = !expanded;
      document.querySelectorAll("details").forEach(function (d) { d.open = expanded; });
      btn.textContent = expanded ? "收起扩展内容" : "展开扩展内容";
    });
  }

  // --- Print ---
  function setupPrint() {
    var btn = document.querySelector("[data-print]");
    if (!btn) return;
    btn.addEventListener("click", function () {
      // Expand all details before printing
      var details = document.querySelectorAll("details");
      var states = [];
      details.forEach(function (d, i) { states[i] = d.open; d.open = true; });
      window.print();
      // Restore
      details.forEach(function (d, i) { d.open = states[i]; });
    });
  }

  // --- Glossary dialogs ---
  function setupGlossaryDialogs() {
    document.querySelectorAll("[data-dialog-open]").forEach(function (trigger) {
      trigger.addEventListener("click", function () {
        var dialogId = trigger.getAttribute("data-dialog-open");
        var dialog = byId(dialogId);
        if (dialog && dialog.tagName === "DIALOG") {
          dialog.showModal();
        }
      });
    });
    document.querySelectorAll("dialog .dialog-close").forEach(function (btn) {
      btn.addEventListener("click", function () {
        btn.closest("dialog").close();
      });
    });
    // Close on backdrop click
    document.querySelectorAll("dialog").forEach(function (dialog) {
      dialog.addEventListener("click", function (e) {
        if (e.target === dialog) dialog.close();
      });
    });
  }

  // --- Render model comparison table ---
  function renderModelComparison() {
    var tbody = byId("modelComparisonBody");
    if (!tbody || !data.modelComparison) return;
    var models = ["llama", "qwen", "deepseek", "glm", "kimi", "minimax"];
    var modelNames = { llama: "Llama", qwen: "Qwen", deepseek: "DeepSeek", glm: "GLM", kimi: "Kimi", minimax: "MiniMax" };
    tbody.innerHTML = data.modelComparison.map(function (row) {
      var cells = models.map(function (m) {
        var val = row[m] || "—";
        var isBase = row.llama === val && m !== "llama";
        var cls = isBase ? "same-text" : "";
        if (!isBase && m !== "llama" && row.llama !== "—" && val !== "—" && val !== row.llama) {
          cls = "diff-highlight";
        }
        return '<td class="' + cls + '">' + esc(val) + "</td>";
      }).join("");
      return "<tr><td>" + esc(row.feature) + "</td>" + cells + "</tr>";
    }).join("");
  }

  // --- Render backend map ---
  function renderBackendMap() {
    var tbody = byId("backendMapBody");
    if (!tbody || !data.backendMap) return;
    tbody.innerHTML = data.backendMap.map(function (row) {
      return "<tr><td>" + (row.mla ? "✓" : "—") + "</td>" +
        "<td>" + (row.sparse ? "✓" : "—") + "</td>" +
        "<td>" + (row.compress ? "✓" : "—") + "</td>" +
        '<td class="backend-path">' + esc(row.backend) + "</td>" +
        '<td class="backend-path">' + esc(row.path) + "</td></tr>";
    }).join("");
  }

  // --- Render protocol groups ---
  function renderProtocolGroups() {
    var root = byId("protocolGrid");
    if (!root || !data.protocolGroups) return;
    root.innerHTML = data.protocolGroups.map(function (group) {
      var tags = group.protocols.map(function (p) {
        return '<span class="proto-tag">' + esc(p) + "</span>";
      }).join("");
      return '<div class="protocol-group"><h4>' + esc(group.name) + "</h4>" +
        '<div class="proto-list">' + tags + "</div></div>";
    }).join("");
  }

  // --- Render linear family ---
  function renderLinearFamily() {
    var tbody = byId("linearFamilyBody");
    if (!tbody || !data.linearFamily) return;
    tbody.innerHTML = data.linearFamily.map(function (row) {
      return "<tr><td>" + esc(row.name) + " <span class=\"small muted\">(:" + row.line + ")</span></td>" +
        "<td>" + esc(row.split) + "</td>" +
        "<td>" + esc(row.usage) + "</td>" +
        "<td>" + esc(row.desc) + "</td></tr>";
    }).join("");
  }

  // --- Render adaptation methods ---
  function renderAdaptMethods() {
    var root = byId("adaptCards");
    if (!root || !data.adaptMethods) return;
    root.innerHTML = data.adaptMethods.map(function (m) {
      return '<div class="adapt-card">' +
        '<span class="adapt-method ' + esc(m.methodEn) + '">' + esc(m.method) + "</span>" +
        "<h4>" + esc(m.method) + "</h4>" +
        "<p>" + esc(m.desc) + "</p>" +
        '<p style="margin-top:8px"><code>' + esc(m.example) + "</code></p>" +
        '<p class="small muted" style="margin-top:4px">' + esc(m.file) + "</p></div>";
    }).join("");
  }

  // --- Render model registry ---
  function renderModelRegistry() {
    var tbody = byId("modelRegistryBody");
    if (!tbody || !data.modelRegistry) return;
    tbody.innerHTML = data.modelRegistry.map(function (row) {
      return "<tr><td><code>" + esc(row.arch) + "</code></td>" +
        "<td><code>" + esc(row.impl) + "</code></td></tr>";
    }).join("");
  }

  // --- Checklist interaction ---
  function setupChecklist() {
    document.querySelectorAll(".check-box").forEach(function (box) {
      box.addEventListener("click", function () {
        box.classList.toggle("checked");
        var text = box.nextElementSibling;
        if (text) text.classList.toggle("done");
      });
    });
  }

  // --- Init ---
  function init() {
    setupThemeToggle();
    setupProgress();
    setupNavHighlight();
    setupMobileNav();
    setupCodeCopy();
    setupExpandDetails();
    setupPrint();
    setupGlossaryDialogs();
    renderModelComparison();
    renderBackendMap();
    renderProtocolGroups();
    renderLinearFamily();
    renderAdaptMethods();
    renderModelRegistry();
    setupChecklist();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
