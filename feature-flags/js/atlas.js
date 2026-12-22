/* Offline navigation, search and technical demos. No fetch or dependencies. */
(function () {
  "use strict";
  var DATA = window.ATLAS_DATA || { documents: [] };
  var root = document.documentElement;
  var isEnglish = root.lang === "en";
  var TEXT = isEnglish ? {
    empty: "No results for “{q}”. Try removing --, using a config key, or searching by topic.",
    more: "Showing first 30 results. Refine your search to narrow them down.",
    themeDark: "Light theme", themeLight: "Dark theme",
    nav: "Menu", closeNav: "Close menu"
  } : {
    empty: "没有找到“{q}”。试试去掉前导 --、改用配置键，或按问题搜索。",
    more: "仅显示前 30 条结果，请继续输入以缩小范围。",
    themeDark: "切换浅色", themeLight: "切换暗色",
    nav: "导航", closeNav: "关闭导航"
  };
  var searchDialog = document.querySelector("[data-search-dialog]");
  var searchInput = document.querySelector("[data-search-input]");
  var searchResults = document.querySelector("[data-search-results]");
  var selectedResult = 0;

  function esc(value) {
    return String(value).replace(/[&<>'"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[c];
    });
  }
  function normalize(value) {
    return String(value || "").toLowerCase().replace(/^--+/, "").replace(/[_\s]+/g, "-").trim();
  }
  function normalizeText(value) {
    // Search prose is tokenized, not slugified. Keep Chinese/ASCII word
    // boundaries so a query containing "版本矩阵" can match "版本 支持 矩阵".
    return String(value || "").toLowerCase().replace(/[_\s]+/g, " ").trim();
  }
  function pageBase() {
    var path = window.location.pathname;
    var marker = "/feature-flags/";
    var index = path.indexOf(marker);
    if (index >= 0) return path.slice(0, index + marker.length);
    // file:// and a copied directory: derive the atlas root from the current
    // document's own data.js URL, which is always relative to the page.
    var script = document.querySelector('script[src$="js/data.js"]');
    if (script) {
      var src = script.getAttribute("src");
      return src.slice(0, src.length - "js/data.js".length);
    }
    return "./";
  }
  function resolveDocUrl(url) {
    if (/^https?:/.test(url)) return url;
    if (window.location.protocol === "file:") return pageBase() + url;
    return pageBase() + url;
  }

  function setupTheme() {
    var button = document.querySelector("[data-theme-toggle]");
    var stored = null;
    try { stored = localStorage.getItem("hub-theme") || localStorage.getItem("atlas-theme"); } catch (e) {}
    var initial = stored || (window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
    function apply(theme) {
      root.setAttribute("data-theme", theme);
      if (button) {
        button.textContent = theme === "dark" ? TEXT.themeDark : TEXT.themeLight;
        button.setAttribute("aria-label", theme === "dark" ? TEXT.themeDark : TEXT.themeLight);
      }
    }
    apply(initial);
    if (button) button.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      apply(next);
      try { localStorage.setItem("hub-theme", next); localStorage.setItem("atlas-theme", next); } catch (e) {}
    });
  }

  function setupLanguage() {
    var button = document.querySelector("[data-lang-toggle]");
    if (!button) return;
    button.addEventListener("click", function () {
      var target = button.getAttribute("data-lang");
      var current = window.location.pathname.split("/").pop() || "index.html";
      var englishPages = {
          "index.html": "guide/index-en.html",
          "config-entry-points.html": "guide/config-entry-points-en.html",
          "quick-start.html": "guide/quick-start-en.html",
          "acceptance.html": "guide/index-en.html",
          "version-matrix.html": "guide/version-matrix-en.html",
          "version-history.html": "guide/version-history-en.html",
          "migration.html": "guide/migration-en.html",
          "env-vars.html": "guide/env-vars-en.html",
          "contributing.html": "guide/contributing-en.html"
        };
        var chinesePages = {
          "index-en.html": "index.html",
          "config-entry-points-en.html": "guide/config-entry-points.html",
          "quick-start-en.html": "guide/quick-start.html",
          "version-matrix-en.html": "reference/version-matrix.html",
          "version-history-en.html": "reference/version-history.html",
          "migration-en.html": "reference/migration.html",
          "env-vars-en.html": "reference/env-vars.html",
          "contributing-en.html": "guide/contributing.html",
          "feature-topics-en.html": "topics/index.html"
        };
        if (target === "en") {
          var destination = englishPages[current];
          if (!destination && window.location.pathname.indexOf("/topics/") >= 0) destination = "guide/feature-topics-en.html";
          window.location.href = resolveDocUrl(destination || "guide/index-en.html");
        } else {
          window.location.href = resolveDocUrl(chinesePages[current] || "index.html");
        }
    });
  }

  function setupNavigation() {
    var toggle = document.querySelector("[data-nav-toggle]");
    var sidebar = document.querySelector("[data-sidebar]");
    var mobileQuery = window.matchMedia("(max-width: 900px)");
    function syncSidebar() {
      if (!sidebar) return;
      var mobile = mobileQuery.matches;
      var open = sidebar.classList.contains("open");
      if (mobile && !open) sidebar.setAttribute("inert", "");
      else sidebar.removeAttribute("inert");
      if (toggle) {
        toggle.setAttribute("aria-expanded", String(mobile && open));
        toggle.textContent = mobile && open ? TEXT.closeNav : TEXT.nav;
      }
      document.body.style.overflow = mobile && open ? "hidden" : "";
    }
    function setOpen(open) {
      if (!sidebar) return;
      sidebar.classList.toggle("open", open);
      syncSidebar();
    }
    if (toggle && sidebar) {
      toggle.setAttribute("aria-expanded", "false");
      toggle.addEventListener("click", function () { setOpen(!sidebar.classList.contains("open")); });
      sidebar.querySelectorAll("a").forEach(function (link) { link.addEventListener("click", function () { if (mobileQuery.matches) setOpen(false); }); });
      document.addEventListener("keydown", function (event) { if (event.key === "Escape" && sidebar.classList.contains("open")) setOpen(false); });
      mobileQuery.addEventListener("change", syncSidebar);
      syncSidebar();
    }
    document.querySelectorAll("[data-print]").forEach(function (button) {
      button.addEventListener("click", function () { window.print(); });
    });
    var bar = document.querySelector(".progress span");
    function update() {
      var height = document.documentElement.scrollHeight - window.innerHeight;
      var percent = height > 0 ? Math.min(100, Math.max(0, window.scrollY / height * 100)) : 0;
      if (bar) bar.style.width = percent.toFixed(2) + "%";
    }
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
  }

  function openSearch() {
    if (!searchDialog) return;
    selectedResult = 0;
    if (typeof searchDialog.showModal === "function") searchDialog.showModal();
    else searchDialog.setAttribute("open", "");
    searchInput.value = "";
    renderSearch("");
    window.setTimeout(function () { searchInput.focus(); }, 0);
  }
  function closeSearch() {
    if (!searchDialog) return;
    if (typeof searchDialog.close === "function") searchDialog.close();
    else searchDialog.removeAttribute("open");
  }
  function scoreDocument(doc, query) {
    var title = normalizeText(doc.title).replace(/\s+/g, "");
    var subtitle = normalizeText(doc.subtitle);
    var text = normalizeText(doc.text);
    var score = 0;
    var tokens = String(query || "").trim().split(/[\s,，]+/).filter(Boolean);
    if (!tokens.length) return 1;
    // Space/comma-separated terms are ANDed. Normalize each term separately;
    // normalizing the whole query first would turn spaces into hyphens and
    // make ordinary Chinese multi-keyword searches return nothing.
    for (var i = 0; i < tokens.length; i += 1) {
      var q = normalizeText(tokens[i]).replace(/\s+/g, "");
      if (!q) continue;
      var tokenScore = 0;
      if (title === q || title === "--" + q) tokenScore += 140;
      else if (title.indexOf(q) === 0) tokenScore += 90;
      else if (title.indexOf(q) >= 0) tokenScore += 60;
      if (normalizeText(doc.subtitle).replace(/\s+/g, "").indexOf(q) >= 0) tokenScore += 25;
      var compactText = text.replace(/\s+/g, "");
      var compactQuery = q.replace(/-/g, "");
      if (text.indexOf(q) >= 0 || compactText.indexOf(compactQuery) >= 0) tokenScore += 12;
      if (q.indexOf("-") >= 0 && title.indexOf(q.replace(/-/g, "")) >= 0) tokenScore += 20;
      if (!tokenScore) return 0;
      score += tokenScore;
    }
    return score;
  }
  function renderSearch(value) {
    if (!searchResults) return;
    var query = String(value || "").trim();
    var matches = DATA.documents.map(function (doc) {
      return { doc: doc, score: query ? scoreDocument(doc, query) : (doc.type === "topic" ? 5 : 1) };
    }).filter(function (item) { return item.score > 0; }).sort(function (a, b) {
      return b.score - a.score || a.doc.title.localeCompare(b.doc.title);
    });
    var totalMatches = matches.length;
    matches = matches.slice(0, 30);
    selectedResult = Math.min(selectedResult, Math.max(0, matches.length - 1));
    if (!matches.length) {
      searchResults.innerHTML = '<div class="search-empty">' + esc(TEXT.empty.replace("{q}", value)) + "</div>";
      return;
    }
    searchResults.innerHTML = matches.map(function (item, index) {
      var doc = item.doc;
      return '<a class="search-result' + (index === selectedResult ? " selected" : "") + '" data-result-index="' + index + '" href="' + esc(resolveDocUrl(doc.url)) + '"><strong>' + esc(doc.title) + '</strong><small>' + esc(doc.type) + '</small><p>' + esc(doc.subtitle) + " · " + esc(doc.text.slice(0, 150)) + "</p></a>";
    }).join("");
    searchResults.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", closeSearch);
    });
    if (totalMatches > matches.length) {
      var more = document.createElement("div");
      more.className = "search-hint";
      more.textContent = TEXT.more;
      searchResults.appendChild(more);
    }
  }
  function setupSearch() {
    document.querySelectorAll("[data-search-open]").forEach(function (button) { button.addEventListener("click", openSearch); });
    var close = document.querySelector("[data-search-close]");
    if (close) close.addEventListener("click", closeSearch);
    if (searchInput) {
      searchInput.addEventListener("input", function () { selectedResult = 0; renderSearch(searchInput.value); });
      searchInput.addEventListener("keydown", function (event) {
        var links = Array.from(searchResults.querySelectorAll(".search-result"));
        if (event.key === "ArrowDown" || event.key === "ArrowUp") {
          event.preventDefault();
          selectedResult = Math.max(0, Math.min(links.length - 1, selectedResult + (event.key === "ArrowDown" ? 1 : -1)));
          links.forEach(function (link, i) { link.classList.toggle("selected", i === selectedResult); });
          if (links[selectedResult]) links[selectedResult].scrollIntoView({ block: "nearest" });
        } else if (event.key === "Enter" && links[selectedResult]) {
          links[selectedResult].click();
        }
      });
    }
    if (searchDialog) searchDialog.addEventListener("click", function (event) {
      if (event.target === searchDialog) closeSearch();
    });
    document.addEventListener("keydown", function (event) {
      var tag = document.activeElement && document.activeElement.tagName;
      if (event.key === "/" && tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") {
        event.preventDefault(); openSearch();
      }
      if (event.key === "Escape" && searchDialog && searchDialog.open) closeSearch();
    });
  }

  function setupFilters() {
    var listInput = document.querySelector("[data-list-filter]");
    var status = document.querySelector("[data-status-filter]");
    function filterList() {
      var query = normalize(listInput ? listInput.value : "");
      var wanted = status ? status.value : "all";
      var visible = 0;
      document.querySelectorAll(".flag-row").forEach(function (row) {
        var matches = (!query || normalize(row.textContent).indexOf(query) >= 0) && (wanted === "all" || row.getAttribute("data-status") === wanted);
        row.hidden = !matches;
        if (matches) visible += 1;
      });
      var empty = document.querySelector("[data-empty]");
      if (empty) empty.hidden = visible > 0;
      var count = document.querySelector("[data-filter-count]");
      if (count) count.textContent = visible + " / " + document.querySelectorAll(".flag-row").length + " 个开关";
    }
    if (listInput) listInput.addEventListener("input", filterList);
    if (status) status.addEventListener("change", filterList);
    if (listInput || status) filterList();
    document.querySelectorAll("[data-table-filter]").forEach(function (input) {
      input.addEventListener("input", function () {
        var query = normalizeText(input.value);
        var visible = 0;
        var total = 0;
        document.querySelectorAll("[data-search-row]").forEach(function (row) {
          var show = !query || normalizeText(row.textContent).indexOf(query) >= 0;
          row.hidden = !show;
          total += 1;
          if (show) visible += 1;
        });
        var count = input.parentElement.querySelector("[data-table-count]");
        if (count) count.textContent = visible + " / " + total + " 条";
        var tableSections = document.querySelectorAll(".arg-category");
        tableSections.forEach(function (section) {
          var rows = section.querySelectorAll("[data-search-row]");
          var any = Array.from(rows).some(function (row) { return !row.hidden; });
          section.hidden = !any;
        });
        var main = input.closest("main");
        var empty = main && main.querySelector(".table-empty");
        if (!empty && main) {
          empty = document.createElement("p");
          empty.className = "empty-state table-empty";
          empty.textContent = "当前筛选没有结果。清空筛选或改用全站搜索。";
          main.appendChild(empty);
        }
        if (empty) empty.hidden = visible > 0;
      });
    });
  }

  function setupCopy() {
    document.querySelectorAll("pre").forEach(function (pre) {
      var button = document.createElement("button");
      button.type = "button"; button.className = "copy-code"; button.textContent = "复制";
      button.addEventListener("click", function () {
        var text = pre.textContent.replace(/复制$/, "");
        function done() { button.textContent = "已复制"; window.setTimeout(function () { button.textContent = "复制"; }, 1400); }
        if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done).catch(done);
        else {
          var area = document.createElement("textarea"); area.value = text; document.body.appendChild(area); area.select();
          try { document.execCommand("copy"); } catch (e) {}
          area.remove(); done();
        }
      });
      pre.appendChild(button);
    });
  }

  function setupDecision() {
    var deploy = document.getElementById("decision-deploy");
    var goal = document.getElementById("decision-goal");
    var version = document.getElementById("decision-version");
    var output = document.getElementById("decision-output");
    if (!deploy || !goal || !version || !output) return;
    var goalMap = {
      memory: { topic: "kv-reuse-pooling", title: "先分清 KV 分摊、格式和卸载", text: "同组 rank 的重复 KV 看 KVPP；布局与量化看 KV 内存格式；跨实例复用看池化。" },
      moe: { topic: "moe-communication", title: "先定位 dispatch / combine 还是专家计算", text: "从 MoE 通信专题开始，按融合、重叠和量化三条路径分别验收。" },
      balance: { topic: "scheduling-eplb", title: "先区分专家负载与请求调度", text: "热点专家看 EPLB；节点角色与长短请求看调度扩展。" },
      graph: { topic: "graphs-compilation", title: "先建立 eager 基线，再引入图", text: "图模式专题包含 capture、replay 与 fallback 的验收顺序。" },
      stability: { topic: "runtime-guard", title: "先保留证据，再开重型调试", text: "从结构化报告开始，按需增加 KV dump、profiler 和热更新。" },
      spec: { topic: "speculative-decoding", title: "先查版本，再谈收益", text: "旧动态投机键已退出主线；算法与收益归因进入投机推理图鉴。" }
    };
    function render() {
      var item = goalMap[goal.value];
      var roleText = { normal: "普通部署", P: "Prefill 节点", D: "Decode 节点", mixed: "PD 混部", rl: "RL rollout" }[deploy.value];
      var extra = deploy.value === "rl" ? " RL 场景还要先读 rl_config 的强制覆盖项。" : (deploy.value === "D" ? " D 节点请特别检查仅 P/仅 D 的部署约束。" : "");
      output.innerHTML = "<h3>" + esc(item.title) + "</h3><p>当前路径：" + esc(version.value) + " · " + esc(roleText) + "。" + esc(item.text + extra) + '</p><p><a href="' + resolveDocUrl("topics/" + item.topic + ".html") + '">进入对应专题</a> · <a href="' + resolveDocUrl("guide/acceptance.html") + '">带上验收清单</a> · <a href="' + resolveDocUrl("reference/version-matrix.html") + '">核对 ' + esc(version.value) + ' 支持情况</a></p>';
    }
    [deploy, goal, version].forEach(function (el) { el.addEventListener("change", render); });
    render();
  }

  function makeDemo(kind, steps, render) {
    var rootEl = document.querySelector('[data-demo="' + kind + '"]');
    if (!rootEl) return;
    var index = 0;
    function draw() {
      render(rootEl, steps[index], index);
      var label = rootEl.querySelector("[data-demo-step]");
      if (label) label.textContent = (index + 1) + " / " + steps.length;
      var prev = rootEl.querySelector("[data-demo-prev]");
      var next = rootEl.querySelector("[data-demo-next]");
      if (prev) prev.disabled = index === 0;
      if (next) next.disabled = index === steps.length - 1;
    }
    var prev = rootEl.querySelector("[data-demo-prev]");
    var next = rootEl.querySelector("[data-demo-next]");
    var reset = rootEl.querySelector("[data-demo-reset]");
    if (prev) prev.addEventListener("click", function () { index = Math.max(0, index - 1); draw(); });
    if (next) next.addEventListener("click", function () { index = Math.min(steps.length - 1, index + 1); draw(); });
    if (reset) reset.addEventListener("click", function () { index = 0; draw(); });
    draw();
  }

  function setupKvppDemo() {
    var steps = [
      { mode: "before", text: "未开启 KVPP：每个 TP rank 都保存 L1–L4 的完整 KV。这里用 4 层 × 4 rank 教学示意，共 16 份层副本。" },
      { mode: "partition", text: "第一步不是压缩 KV，而是给每一层指定一个所有者。层的内容没有改变，改变的是保存位置。" },
      { mode: "after", text: "开启后：每个 rank 只常驻自己负责的层，4 层在整个 TP 域内只保留 4 份。需要其他层时通过组内通信恢复。" },
      { mode: "pcp", text: "若还有 PCP，分摊域扩大为 TP × PCP，而不是跨 DP replica 或 PP stage。图中仍只显示每个 rank 自己负责的层；域变大不等于恢复全复制。容量收益与通信成本必须分别验收。" }
    ];
    makeDemo("kvpp", steps, function (rootEl, step) {
      var grid = rootEl.querySelector("[data-kvpp-grid]");
      var html = "";
      for (var rank = 0; rank < 4; rank += 1) {
        html += '<div class="kv-rank"><strong>Rank ' + rank + "</strong>";
        for (var layer = 1; layer <= 4; layer += 1) {
          var owned = (layer - 1) % 4 === rank;
          var show = step.mode === "before" || step.mode === "partition" || owned;
          if (show) html += '<div class="kv-layer ' + (step.mode !== "before" && owned ? "shared" : "") + '"><span>L' + layer + "</span><span>" + (step.mode === "before" ? "full KV" : owned ? "owner" : "assigned") + "</span></div>";
        }
        grid.innerHTML = html + "</div>";
        html = grid.innerHTML;
      }
      grid.innerHTML = html;
      rootEl.querySelector("[data-demo-text]").textContent = step.text;
    });
  }

  function setupEplbDemo() {
    var steps = [
      { text: "初始状态：rank 0 的专家 A 过热，rank 1/2/3 仍有空闲。这里的热度是教学值，不是实测数据。", move: false },
      { text: "先采集 rank 级专家负载。EPLB 优化的是专家放置，不是简单把请求平均分配。", move: false },
      { text: "将热点专家的一部分副本/权重迁移到空闲 rank。重排本身有通信与同步成本。", move: true },
      { text: "重排后负载更均匀，但仍要观察 TPOT、系统吞吐与重排频率；不能只凭这张图宣称加速。", move: true }
    ];
    makeDemo("eplb", steps, function (rootEl, step, index) {
      var loads = index < 2 ? [92, 34, 28, 22] : [48, 46, 43, 39];
      rootEl.querySelector("[data-eplb-grid]").innerHTML = loads.map(function (load, rank) {
        return '<div class="eplb-rank"><strong>Rank ' + rank + " · load " + load + '</strong><div class="expert ' + (rank === 0 && index < 2 ? "hot" : "") + '"><span>Expert A</span><span>' + (rank === 0 && index < 2 ? "hot" : "replica") + '</span></div><div class="expert ' + (step.move && rank === 2 ? "moved" : "") + '"><span>Expert B</span><span>' + (step.move && rank === 2 ? "moved" : "local") + "</span></div></div>";
      }).join("");
      rootEl.querySelector("[data-demo-text]").textContent = step.text;
    });
  }

  function setupTrackDemo(kind, stages, steps) {
    makeDemo(kind, steps, function (rootEl, step, index) {
      var selector = kind === "moe" ? "[data-moe-track]" : "[data-graph-track]";
      rootEl.querySelector(selector).innerHTML = stages.map(function (stage, i) {
        return '<div class="' + kind + '-stage ' + (i <= index ? "active" : "") + '"><strong>' + esc(stage[0]) + "</strong><small>" + esc(stage[1]) + "</small></div>";
      }).join("");
      rootEl.querySelector("[data-demo-text]").textContent = step;
    });
  }

  function setupPdChecker() {
    var rootEl = document.querySelector('[data-demo="pd"]');
    if (!rootEl) return;
    var role = rootEl.querySelector("[data-pd-role]");
    var goal = rootEl.querySelector("[data-pd-goal]");
    var output = rootEl.querySelector("[data-pd-result]");
    var rules = DATA.pdRules || {};
    var labels = {
      P: "✅ P 节点", D: "✅ D 节点", both: "✅ 双端", mixed: "✅ 仅 PD 混部",
      "n/a": "— 不适用", unknown: "◻️ 未见官方说明"
    };
    function render() {
      var rule = rules[goal.value];
      if (!rule) return;
      var deployment = rule.deployment || {};
      var pd = deployment.pd || "unknown";
      var supported = pd === "both" || pd === role.value || (role.value === "mixed" && pd === "mixed");
      var heading = supported ? "可评估" : (pd === "unknown" ? "需单独核对" : "不要照搬");
      var note = deployment.note && deployment.note.zh ? deployment.note.zh : rule.desc;
      output.innerHTML = "<h3>" + esc(heading) + "</h3><p><strong>部署形态：" + esc(labels[pd] || pd) + "</strong></p><p>" + esc(note) + '</p><p><a href="' + resolveDocUrl("flags/" + rule.slug + '.html') + '">查看开关详情与官方出处</a></p><p class="small muted">此结论由该开关 YAML 的 deployment 字段生成；unknown 不代表禁止，只表示官方未给出专门约束。</p>';
    }
    role.addEventListener("change", render); goal.addEventListener("change", render); render();
  }

  function setupMetricCalculator() {
    var button = document.getElementById("metric-run");
    if (!button) return;
    button.addEventListener("click", function () {
      var ttft = Number(document.getElementById("metric-ttft").value);
      var rawTtft = document.getElementById("metric-ttft").value.trim();
      var lines = document.getElementById("metric-events").value.split(/\n/).map(function (line) { return line.trim(); }).filter(Boolean);
      var events = [];
      var error = "";
      if (!rawTtft || !isFinite(ttft) || ttft < 0) error = "TTFT 必须是非负数字，不能留空。";
      lines.forEach(function (line) {
        var parts = line.split("/").map(function (x) { return Number(x.trim()); });
        if (parts.length !== 2 || !isFinite(parts[0]) || !isFinite(parts[1]) || parts[1] <= 0) error = "每行请写成“时间ms / Token数”，例如 140 / 3。";
        else events.push({ time: parts[0], tokens: parts[1] });
      });
      var output = document.getElementById("metric-output");
      if (!error) {
        var previousTime = ttft;
        for (var i = 0; i < events.length; i += 1) {
          if (events[i].time <= previousTime) {
            error = "输出事件时间必须严格递增，且第一个事件时间必须大于 TTFT。";
            break;
          }
          previousTime = events[i].time;
        }
      }
      if (error || !events.length) { output.innerHTML = "<p>" + esc(error || "请至少输入一个后续输出事件。") + "</p>"; return; }
      var intervals = [];
      var previous = ttft;
      var tokensAfterFirst = 0;
      events.forEach(function (event) { intervals.push(event.time - previous); previous = event.time; tokensAfterFirst += event.tokens; });
      var e2el = previous;
      var meanItl = intervals.reduce(function (a, b) { return a + b; }, 0) / intervals.length;
      var tpot = tokensAfterFirst > 0 ? (e2el - ttft) / tokensAfterFirst : null;
      output.innerHTML = "<h3>计算结果</h3><p>E2EL = " + e2el.toFixed(1) + " ms；输出事件间隔数 = " + intervals.length + "；后续 Token 数 = " + tokensAfterFirst + "</p><p>mean ITL = " + meanItl.toFixed(2) + " ms / 事件" + (tpot === null ? "；TPOT 无有效定义（N−1=0）" : "；TPOT = " + tpot.toFixed(2) + " ms / Token") + "</p><p>不要用 Token 数乘 mean ITL 重建总时间；总时间使用事件间隔数。</p>";
    });
  }

  setupTheme();
  setupLanguage();
  setupNavigation();
  setupSearch();
  setupFilters();
  setupCopy();
  setupDecision();
  setupKvppDemo();
  setupEplbDemo();
  setupTrackDemo("moe", [["Dispatch", "路由通信"], ["Expert FFN", "专家计算"], ["Combine", "结果收回"], ["Fused path", "融合执行"]], ["先看未融合路径：dispatch、专家计算与 combine 是清晰的串行阶段。", "融合的目标是把通信和专家计算组织成更高效的算子路径，而不是改变专家路由结果。", "MegaMoe 是另一种融合选择，需要模型、硬件与并行配置共同支持。", "验收时同时看 token 容量、精度和稳态性能；超过容量上限可能不是简单地变慢。"]);
  setupTrackDemo("graph", [["Eager", "正确性基线"], ["Capture", "覆盖形状"], ["Replay", "稳态执行"], ["Fallback", "检查回退"]], ["先用 eager 验证模型、权重和其他开关。如果基线就不正确，图模式只会放大排查难度。", "capture 必须覆盖实际 batch 与投机验证形状；首轮耗时会包含捕获成本。", "replay 阶段才适合测量稳态收益，同时观察显存和图命中日志。", "发生回退时先找原因，不要把“配置了图模式”当成“全程都在图里运行”。"]);
  setupPdChecker();
  setupMetricCalculator();
})();
