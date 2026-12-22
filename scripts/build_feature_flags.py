#!/usr/bin/env python3
"""Build the offline feature-flag atlas from the handbook's YAML + Markdown.

The output is plain HTML/CSS/JS. No runtime fetch, modules, CDN or web fonts.
Run from the hub root: python scripts/build_feature_flags.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "handbook-v1"
OUT = ROOT / "feature-flags"
sys.path.insert(0, str(ROOT / "scripts"))
from atlas_content import CATEGORY_LABELS, GUIDES, TOPICS, VERSIONS  # noqa: E402

MD = markdown.Markdown(extensions=["extra", "toc", "admonition", "sane_lists"], output_format="html")


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def load_flags():
    result = []
    for path in sorted((ROOT / "data" / "flags").glob("*.yaml")):
        item = yaml.safe_load(path.read_text(encoding="utf-8"))
        item["slug"] = item["key"].replace("_", "-")
        result.append(item)
    return result


def load_engine_args():
    data = yaml.safe_load((ROOT / "data" / "engine-args.yaml").read_text(encoding="utf-8"))
    return data["args"]


def read_doc(name: str) -> str:
    path = SRC / "docs" / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def md(text: str) -> str:
    MD.reset()
    return MD.convert(text)


def body_without_title(text: str) -> str:
    text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", text, flags=re.S)
    return re.sub(r"^#\s+.*$", "", text, count=1, flags=re.M).strip()


def rewrite_links(fragment: str, lang="zh") -> str:
    def repl(match):
        href = match.group(1)
        if href.startswith(("http://", "https://", "#", "mailto:")):
            return match.group(0)
        target, _, anchor = href.partition("#")
        suffix = f"#{anchor}" if anchor else ""
        target = target.replace(".en.md", ".md").replace(".md", "")
        mapping = {
            "feature-topics": "../topics/index.html",
            "../feature-topics": "../topics/index.html",
            "quick-start": "../guide/quick-start.html",
            "../quick-start": "../guide/quick-start.html",
            "config-entry-points": "../guide/config-entry-points.html",
            "../config-entry-points": "../guide/config-entry-points.html",
            "version-matrix": "../reference/version-matrix.html",
            "../version-matrix": "../reference/version-matrix.html",
            "version-history": "../reference/version-history.html",
            "../version-history": "../reference/version-history.html",
            "migration": "../reference/migration.html",
            "../migration": "../reference/migration.html",
            "env-vars": "../reference/env-vars.html",
            "../env-vars": "../reference/env-vars.html",
            "contributing": "../guide/contributing.html",
            "../contributing": "../guide/contributing.html",
        }
        if target in mapping:
            return f'href="{mapping[target]}{suffix}"'
        # Links inside a flag page are sibling pages; links from the old root
        # or engine-args pages carry a flags/ prefix.
        if target.startswith("../flags/"):
            slug = target.split("/", 2)[2]
            return f'href="{slug}.html{suffix}"'
        if target.startswith("flags/"):
            slug = target.split("/", 1)[1]
            if slug in ("index", "index.en"):
                return f'href="../flags/index.html{suffix}"'
            return f'href="../flags/{slug}.html{suffix}"'
        if target.startswith("../engine-args/"):
            slug = target.split("/", 2)[2]
            if slug in ("index", "index.en"):
                return f'href="../engine-args/index.html{suffix}"'
            if slug.endswith(".json"):
                return f'href="../{slug}{suffix}"'
            return f'href="../engine-args/{slug}.html{suffix}"'
        if target.startswith("engine-args/"):
            slug = target.split("/", 1)[1]
            if slug in ("index", "index.en"):
                return f'href="../engine-args/index.html{suffix}"'
            return f'href="../engine-args/{slug}.html{suffix}"'
        if target.endswith(".json"):
            return f'href="../{target}"'
        if target.startswith("../") and "/" in target:
            # Preserve links to the sibling speculative-decoding atlas.
            return f'href="{target}{suffix}"'
        if target and "/" not in target:
            # Sibling flag detail page.
            return f'href="{target}.html{suffix}"'
        return match.group(0)
    return re.sub(r'href="([^"]+)"', repl, fragment)


def convert_markdown(text: str, lang="zh", doc_type="flag") -> str:
    # The legacy MkDocs admonition syntax is understood by the Markdown
    # extension. Strip generator markers and turn topic back-links into the
    # new topic pages before normal link rewriting.
    text = re.sub(r"<!-- (?:DEPLOY|TABLE|MATRIX|EA_TABLE)_(?:START|END) -->", "", text)
    for topic in TOPICS:
        text = text.replace(f"../feature-topics.md#{topic['anchor']}", f"../topics/{topic['slug']}.html")
        text = text.replace(f"feature-topics.md#{topic['anchor']}", f"../topics/{topic['slug']}.html")
    text = re.sub(r"(?:\.\./)?feature-topics\.md", "../topics/index.html", text)
    fragment = md(body_without_title(text))
    fragment = fragment.replace(":white_check_mark:", "✓")
    fragment = rewrite_links(fragment, lang)
    if doc_type == "engine":
        engine_slugs = {a["arg"] for a in load_engine_args()}
        def sibling_link(match):
            slug = match.group(1)
            folder = "engine-args" if slug in engine_slugs else "flags"
            return f'href="../{folder}/{slug}.html"'
        fragment = re.sub(r'href="(?!https?://|#|../)([^"/]+)\.html"', sibling_link, fragment)
    return fragment


def default_value(value) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    return json.dumps(value, ensure_ascii=False)


def status_badge(status: str) -> str:
    labels = {"active": "active", "deprecated": "deprecated", "removed": "removed", "planned": "planned", "derived": "derived"}
    return f'<span class="status {esc(status)}">{esc(labels.get(status, status))}</span>'


def rel_prefix(depth: int) -> str:
    return "../" * depth


def page(title: str, body: str, *, depth=1, lang="zh", description="", section="guide", extra_head="") -> str:
    p = "" if depth == 0 else rel_prefix(depth)
    other = "en" if lang == "zh" else "zh"
    other_text = "English" if lang == "zh" else "中文"
    ui = {
        "search": "搜索" if lang == "zh" else "Search",
        "theme": "切换浅色" if lang == "zh" else "Light theme",
        "print": "打印" if lang == "zh" else "Print",
        "nav": "导航" if lang == "zh" else "Menu",
        "placeholder": "搜索开关、--参数、问题或主题…" if lang == "zh" else "Search flags, --args, topics or versions…",
        "hint": "支持中文、配置键、前导 -- 与版本号；↑↓ 选择，Enter 打开。" if lang == "zh" else "Search flags, --args and versions; ↑↓ to select, Enter to open.",
        "close": "关闭搜索" if lang == "zh" else "Close search",
        "skip": "跳到正文" if lang == "zh" else "Skip to content",
        "learning": "按问题学习" if lang == "zh" else "Learn by problem",
        "offline": "纯静态 · 可离线 · 无 CDN" if lang == "zh" else "Static · Offline · No CDN",
    }
    nav = [
        ("home", f"{p}index.html", "学习路径" if lang == "zh" else "Learning path"),
        ("topics", f"{p}topics/index.html", "专题图鉴" if lang == "zh" else "Topics"),
        ("flags", f"{p}flags/index.html", "特性开关" if lang == "zh" else "Feature flags"),
        ("engine", f"{p}engine-args/index.html", "引擎参数" if lang == "zh" else "Engine args"),
        ("acceptance", f"{p}guide/acceptance.html", "验收排障" if lang == "zh" else "Acceptance"),
        ("reference", f"{p}reference/version-matrix.html", "版本与迁移" if lang == "zh" else "Versions"),
    ]
    links = "\n".join(f'<a href="{href}" class="{"active" if key == section else ""}">{esc(label)}</a>' for key, href, label in nav)
    topic_links = "\n".join(f'<a href="{p}topics/{t["slug"]}.html"><span>{t["number"]}</span>{esc(t["title"] if lang == "zh" else t["title_en"])}</a>' for t in TOPICS)
    return f'''<!doctype html>
<html lang="{'en' if lang == 'en' else 'zh-CN'}" data-theme="dark">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · vLLM Ascend 特性开关图鉴</title>
<meta name="description" content="{esc(description or title)}">
<meta name="color-scheme" content="dark light">
<script>(function(){{try{{var t=localStorage.getItem("hub-theme")||localStorage.getItem("atlas-theme");if(!t&&window.matchMedia)t=window.matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.setAttribute("data-theme",t||"dark");}}catch(e){{}}}})();</script>
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}assets/fonts/noto-sans-sc/index.css"><link rel="stylesheet" href="{p}css/atlas.css">
{extra_head}
</head>
<body>
<a class="skip-link" href="#main">{ui['skip']}</a>
<header class="topbar">
  <a class="brand" href="{p}index.html"><span class="brand-mark" aria-hidden="true"></span><span>Feature Flag <strong>Atlas</strong><small>vLLM Ascend · 特性开关图鉴</small></span></a>
  <button class="nav-toggle" type="button" data-nav-toggle aria-label="展开导航">{ui['nav']}</button>
  <div class="top-actions">
    <button class="search-open" type="button" data-search-open aria-label="{ui['search']}"><span>{ui['search']}</span><kbd>/</kbd></button>
    <button class="tool" type="button" data-lang-toggle data-lang="{other}">{other_text}</button>
    <button class="tool" type="button" data-theme-toggle>{ui['theme']}</button>
    <button class="tool print-tool" type="button" data-print>{ui['print']}</button>
  </div>
  <div class="progress" aria-hidden="true"><span></span></div>
</header>
<div class="shell">
<aside class="sidebar" data-sidebar>
  <nav class="main-nav" aria-label="主导航">{links}</nav>
  <div class="side-label">{ui['learning']}</div>
  <nav class="topic-nav">{topic_links}</nav>
  <div class="sidebar-foot"><a href="{p}../speculative-decoding/index.html">投机推理技术图鉴 ↗</a><br>{ui['offline']}</div>
</aside>
<main id="main" class="main">{body}</main>
</div>
<dialog class="search-dialog" data-search-dialog aria-label="全站搜索">
  <div class="search-head"><input type="search" data-search-input placeholder="{ui['placeholder']}" aria-label="{ui['search']}" autocomplete="off"><button type="button" data-search-close aria-label="{ui['close']}">×</button></div>
  <div class="search-hint">{ui['hint']}</div>
  <div class="search-results" data-search-results></div>
</dialog>
<script src="{p}js/data.js"></script><script src="{p}js/atlas.js"></script>
</body></html>'''


def flag_summary(flag, lang="zh"):
    return flag["desc"][lang]


def flag_card(flag, lang="zh", depth=2):
    p = flag.get("_link_prefix", "")
    href = f"{flag['slug']}.html" if p == "sibling" else f"{p}flags/{flag['slug']}.html"
    return f'''<a class="flag-row" href="{href}" data-status="{flag['status']}">
<span class="flag-key"><code>{esc(flag['key'])}</code><small>{esc(flag['name'][lang])}</small></span>
<span class="flag-default"><small>默认</small><code>{esc(default_value(flag['default']))}</code></span>
<span>{status_badge(flag['status'])}</span>
<span class="flag-desc">{esc(flag_summary(flag, lang))}</span></a>'''


def diagram(kind: str) -> str:
    diagrams = {
        "moe": [("Token 路由", "按专家分配"), ("Dispatch", "跨 rank 通信"), ("Expert FFN", "本地计算"), ("Combine", "结果收回")],
        "eplb": [("负载采集", "rank 级专家负载"), ("放置决策", "识别热点与冷点"), ("专家重排", "权重迁移"), ("恢复服务", "观察均衡收益")],
        "memory": [("权重 / KV", "先确定优化对象"), ("布局", "NZ / T-major"), ("量化", "C8 / FP8"), ("卸载", "DRAM / 主机")],
        "graph": [("Eager", "建立正确性基线"), ("Capture", "覆盖实际形状"), ("Replay", "减少 launch"), ("Fallback", "检查回退原因")],
        "pd": [("Prefill 节点", "算力与 TTFT"), ("KV Transfer", "角色与连接器"), ("Decode 节点", "带宽与 TPOT"), ("统一验收", "双端分别度量")],
        "kvpp": [("重复 KV", "每个 TP rank 一份"), ("按层分片", "层所有权划分"), ("TP × PCP 域", "不是整个 DP/PP"), ("容量提升", "再测真实吞吐")],
        "spec": [("Draft", "便宜地提出候选"), ("Target verify", "一次前向验证"), ("连续前缀", "首个拒绝即截断"), ("成本验收", "AL 不等于加速")],
        "guard": [("检测器", "重复 / 非有限值"), ["结构化报告", "先保留证据"], ("KV dump", "受配额控制"), ("复盘", "修复后关闭调试")],
        "rl": [("Rollout", "推理生成样本"), ("权重同步", "训练与推理一致"), ("配置刷新", "每轮重置"), ("质量门", "再评估性能")],
    }
    cells = diagrams[kind]
    content = []
    for i, (title, sub) in enumerate(cells):
        content.append(f'<div class="flow-cell"><span>{i+1:02d}</span><strong>{esc(title)}</strong><small>{esc(sub)}</small></div>')
        if i < len(cells) - 1:
            content.append('<div class="flow-arrow" aria-hidden="true">→</div>')
    return '<div class="flow-diagram">' + "".join(content) + "</div>"


def demo_block(kind: str) -> str:
    if kind == "kvpp":
        return '''<section class="demo" data-demo="kvpp"><div class="demo-head"><div><span class="section-label">交互演示</span><h3>KVPP：从重复存储到按层分摊</h3></div><span class="demo-step" data-demo-step></span></div><div class="demo-controls"><button data-demo-prev>上一步</button><button data-demo-next>下一步</button><button data-demo-reset>重置</button></div><div class="kvpp-grid" data-kvpp-grid></div><p data-demo-text class="demo-explain" aria-live="polite"></p><noscript><p>启用 JavaScript 可逐步查看。核心结论：KVPP 的分摊域是 TP × PCP，不是整个 DP 或 PP。</p></noscript></section>'''
    if kind == "eplb":
        return '''<section class="demo" data-demo="eplb"><div class="demo-head"><div><span class="section-label">交互演示</span><h3>EPLB：热点专家如何迁移</h3></div><span class="demo-step" data-demo-step></span></div><div class="demo-controls"><button data-demo-prev>上一步</button><button data-demo-next>下一步</button><button data-demo-reset>重置</button></div><div class="eplb-grid" data-eplb-grid></div><p data-demo-text class="demo-explain" aria-live="polite"></p></section>'''
    if kind == "moe":
        return '''<section class="demo" data-demo="moe"><div class="demo-head"><div><span class="section-label">交互演示</span><h3>MC2：融合改变的是执行路径，不是路由语义</h3></div><span class="demo-step" data-demo-step></span></div><div class="demo-controls"><button data-demo-prev>上一步</button><button data-demo-next>下一步</button><button data-demo-reset>重置</button></div><div class="moe-demo-track" data-moe-track></div><p data-demo-text class="demo-explain" aria-live="polite"></p></section>'''
    if kind == "graph":
        return '''<section class="demo" data-demo="graph"><div class="demo-head"><div><span class="section-label">配置决策</span><h3>图模式：先正确，再捕获，最后看稳态</h3></div><span class="demo-step" data-demo-step></span></div><div class="demo-controls"><button data-demo-prev>上一步</button><button data-demo-next>下一步</button><button data-demo-reset>重置</button></div><div class="graph-demo-track" data-graph-track></div><p data-demo-text class="demo-explain" aria-live="polite"></p></section>'''
    if kind == "pd":
        return '''<section class="demo" data-demo="pd"><div class="demo-head"><div><span class="section-label">配置检查器</span><h3>同一个开关，P 与 D 不一定同配</h3></div></div><div class="pd-checker"><label>节点角色<select data-pd-role><option value="P">Prefill / kv_producer</option><option value="D">Decode / kv_consumer</option><option value="mixed">PD 混部</option></select></label><label>目标<select data-pd-goal><option value="kvpp">KVPP 分摊 KV</option><option value="recompute">重计算调度</option><option value="mlapo">MLAPO</option><option value="short">短请求优先</option></select></label></div><div class="decision-result" data-pd-result aria-live="polite"></div><p class="small muted">这是依据手册部署约束做的阅读导航，不替代当前版本的启动校验。</p></section>'''
    return ""


def build_home(flags, args):
    removed = [f for f in flags if f["status"] == "removed"]
    topic_cards = []
    for t in TOPICS:
        topic_cards.append(f'''<a class="topic-card" href="topics/{t['slug']}.html"><span class="topic-no">{t['number']}</span><div><h3>{esc(t['title'])}</h3><p>{esc(t['problem'])}</p><span class="text-link">进入专题</span></div></a>''')
    body = f'''
<section class="atlas-hero">
  <div class="hero-copy"><p class="eyebrow">vLLM Ascend · Feature Flag Atlas</p><h1>别从参数表开始。<br>从推理链路开始。</h1><p class="hero-lead">74 个特性开关、111 个引擎参数，按它们解决的问题重新组织。先看数据如何流动，再决定配置什么、如何验收。</p><div class="hero-actions"><a class="button primary" href="#decision">帮我选配置</a><a class="button" href="flags/index.html">直接查开关</a></div><div class="hero-meta"><span>74 flags</span><span>111 engine args</span><span>5 versions</span><span>offline first</span></div></div>
  <div class="config-map" aria-label="配置数据流"><div class="map-caption">一份配置，经过三层裁决</div><div class="map-row"><span>01</span><strong>vllm serve</strong><small>CLI / JSON</small></div><div class="map-connector">↓</div><div class="map-row accent"><span>02</span><strong>vLLM Config</strong><small>通用引擎参数</small></div><div class="map-side">additional-config<br>平台透传</div><div class="map-connector">↓</div><div class="map-row accent-2"><span>03</span><strong>AscendConfig</strong><small>校验 · 派生 · 互斥</small></div><div class="map-connector">↓</div><div class="map-row"><span>04</span><strong>NPU Runtime</strong><small>算子 · 图 · 调度</small></div><p>“配置被接受”不等于“特性已生效”。最终行为以当前版本的源码校验与运行日志为准。</p></div>
</section>
<section class="search-band"><div><span class="section-label">先分清两层配置</span><h2>引擎参数管通用运行，特性开关管昇腾扩展。</h2><p>引擎参数是 vLLM 的“通用驾驶台”，特性开关是 Ascend 的“平台扩展面板”。</p><a href="guide/config-entry-points.html">查看区别与图配置示例</a></div><button class="hero-search" data-search-open><span>搜索开关、参数或问题</span><kbd>/</kbd></button></section>
<section id="decision" class="chapter"><div class="chapter-head"><span>01</span><div><h2>先选任务，再看参数</h2><p>这个决策器只负责把你送到正确的专题，不生成未经验证的“最佳配置”。</p></div></div><div class="decision-panel"><div class="decision-fields"><label>部署形态<select id="decision-deploy"><option value="normal">普通 / 未分离</option><option value="P">PD 分离 · Prefill</option><option value="D">PD 分离 · Decode</option><option value="mixed">PD 混部</option><option value="rl">RL rollout</option></select></label><label>主要目标<select id="decision-goal"><option value="memory">显存与 KV 容量</option><option value="moe">MoE 通信与专家计算</option><option value="balance">负载不均与调度</option><option value="graph">启动与图执行</option><option value="stability">异常检测与排障</option><option value="spec">投机解码</option></select></label><label>版本<select id="decision-version"><option>main</option><option>v0.34.0rc1</option><option>v0.32.0rc1</option><option>v0.30.0</option><option>v0.23.0</option></select></label></div><div id="decision-output" class="decision-output" aria-live="polite"></div></div></section>
<section class="chapter"><div class="chapter-head"><span>02</span><div><h2>九个问题，九条学习路径</h2><p>每个专题都包含机制图、配置决策、验收指标和成员开关。</p></div></div><div class="topic-grid">{''.join(topic_cards)}</div></section>
<section class="chapter split-chapter"><div><span class="section-label">先排雷</span><h2>{len(removed)} 个键已退出当前主线</h2><p>旧页面仍然保留，用来解释历史配置和迁移；新部署请先查版本矩阵。</p><a class="text-link" href="reference/version-matrix.html">查看五版本支持矩阵</a></div><div class="removed-list">{''.join(f'<a href="flags/{f["slug"]}.html"><code>{esc(f["key"])}</code><span>removed</span></a>' for f in removed[:8])}</div></section>
<section class="chapter acceptance-strip"><div><span class="section-label">最后一步不是启动</span><h2>把“能跑”验收成“值得开”。</h2></div><div class="metric-flow"><span>固定基线</span><i>→</i><span>单变量对照</span><i>→</i><span>时延 + 吞吐 + 显存</span><i>→</i><span>质量门</span></div><a class="button" href="guide/acceptance.html">进入验收与排障</a></section>'''
    return page("特性开关图鉴", body, depth=0, section="home", description="按推理链路学习 vLLM Ascend 特性开关：机制图、配置决策、交互演示与验收排障。")


def build_topics(flags):
    by_key = {f["key"]: f for f in flags}
    index_cards = []
    for t in TOPICS:
        index_cards.append(f'<a class="topic-card" href="{t["slug"]}.html"><span class="topic-no">{t["number"]}</span><div><h3>{esc(t["title"])}</h3><p>{esc(t["problem"])}</p></div></a>')
        rows = []
        for key in t["keys"]:
            if key in by_key:
                item = dict(by_key[key])
                item["_link_prefix"] = "../"
                rows.append(flag_card(item, depth=2))
        decisions = "".join(f'<li><strong>{esc(title)}</strong><p>{esc(text)}</p></li>' for title, text in t["decision"])
        body = f'''<header class="page-hero"><span class="section-label">专题 {t['number']} · {esc(t['title_en'])}</span><h1>{esc(t['title'])}</h1><p>{esc(t['problem'])}</p></header>
<section class="mechanism"><div class="section-heading"><h2>数据如何流动</h2><p>先定位开关作用的阶段，再看它与上下游的约束。</p></div>{diagram(t['diagram'])}</section>
{demo_block(t['demo']) if t['demo'] else ''}
<section class="chapter"><div class="section-heading"><h2>配置决策</h2><p>按问题收敛，而不是一次打开整组开关。</p></div><ol class="decision-list">{decisions}</ol></section>
<section class="chapter"><div class="section-heading"><h2>怎么验收</h2></div><div class="callout accept"><p>{esc(t['acceptance'])}</p></div><a href="../guide/acceptance.html">使用统一验收清单与指标口径</a></section>
<section class="chapter"><div class="section-heading"><h2>成员开关</h2><p>{len(rows)} 个相关配置键；已移除项保留用于迁移。</p></div><div class="flag-list">{''.join(rows)}</div></section>'''
        (OUT / "topics" / f"{t['slug']}.html").write_text(page(t["title"], body, section="topics"), encoding="utf-8")
    body = f'''<header class="page-hero"><span class="section-label">Learning paths</span><h1>按问题进入专题</h1><p>机制图解释“为什么”，配置决策解释“怎么选”，验收清单解释“是否值得开”。</p></header><div class="topic-grid">{''.join(index_cards)}</div>'''
    (OUT / "topics" / "index.html").write_text(page("专题图鉴", body, section="topics"), encoding="utf-8")


def build_flags(flags):
    cards = "".join(flag_card(dict(f, _link_prefix="sibling")) for f in flags)
    body = f'''<header class="page-hero"><span class="section-label">74 configuration keys</span><h1>特性开关总览</h1><p>默认值、状态与五版本支持均来自同一份 YAML 数据。点击任意键进入机制、约束与验收。</p></header><div class="filter-bar"><input type="search" data-list-filter aria-label="筛选特性开关" placeholder="在当前列表筛选…"><select data-status-filter aria-label="按状态筛选"><option value="all">全部状态</option><option value="active">active</option><option value="deprecated">deprecated</option><option value="removed">removed</option><option value="derived">derived</option><option value="planned">planned</option></select><button data-search-open>全站搜索</button><output class="filter-count" data-filter-count aria-live="polite"></output></div><div class="flag-list" data-filter-list>{cards}</div><p class="empty-state" data-empty hidden>当前筛选没有结果。清空筛选或改用全站搜索。</p>'''
    (OUT / "flags" / "index.html").write_text(page("特性开关总览", body, section="flags"), encoding="utf-8")
    for f in flags:
        source = SRC / "docs" / "flags" / f"{f['slug']}.md"
        content = convert_markdown(source.read_text(encoding="utf-8")) if source.exists() else f"<p>{esc(f['desc']['zh'])}</p>"
        # Remove only the legacy metadata table, not a content table such as
        # runtime-config's three-key overview.
        content = re.sub(r"<table>\s*<thead>\s*<tr>\s*<th>属性</th>.*?</table>", "", content, count=1, flags=re.S)
        version_cells = "".join(f'<span class="version-chip {"yes" if f["version_support"].get(v) else "no"}"><small>{esc(v)}</small>{"✓" if f["version_support"].get(v) else "—"}</span>' for v in VERSIONS)
        warning = ""
        if f["status"] == "removed":
            warning = '<div class="callout danger"><strong>已退出当前主线。</strong><p>本页用于理解旧配置与迁移，不建议新部署直接照搬。请先核对下方版本支持。</p></div>'
        elif f["status"] == "deprecated":
            warning = '<div class="callout draft"><strong>已弃用。</strong><p>保留用于旧版本兼容；新部署请优先使用备注中的替代配置。</p></div>'
        elif f["status"] == "derived":
            warning = '<div class="callout"><strong>已改为派生配置。</strong><p>该键仍存在于源码，但由其他参数自动决定，直接传入不会生效。这里不是“特性已移除”，请按备注中的上游参数配置。</p></div>'
        body = f'''<header class="flag-hero"><div class="breadcrumbs"><a href="../topics/index.html">专题</a><span>/</span><a href="index.html">特性开关</a></div><div class="flag-title-line"><h1><code>{esc(f['key'])}</code></h1>{status_badge(f['status'])}</div><p>{esc(f['desc']['zh'])}</p><div class="fact-grid"><div><small>类型</small><code>{esc(f['type'])}</code></div><div><small>默认值</small><code>{esc(default_value(f['default']))}</code></div><div><small>硬件</small><strong>{esc(', '.join(f.get('hardware', [])) or 'All')}</strong></div><div><small>旧环境变量</small><code>{esc(f.get('legacy_env', '—'))}</code></div></div><div class="version-strip">{version_cells}</div></header>{warning}<article class="doc-content">{content}</article><footer class="source-note"><strong>数据出处</strong><p>{esc(f.get('source', '见正文官方出处'))}</p><a href="../reference/version-matrix.html">在版本矩阵中查看</a></footer>'''
        (OUT / "flags" / f"{f['slug']}.html").write_text(page(f["key"], body, section="flags", description=f["desc"]["zh"]), encoding="utf-8")


def source_label(url: str) -> str:
    """Turn a docs URL into a useful, short provenance label."""
    from urllib.parse import unquote, urlsplit
    path = unquote(urlsplit(url).path)
    if "/tutorials/models/" in path:
        return path.split("/tutorials/models/", 1)[1].removesuffix(".html")
    if "/tutorials/features/" in path:
        return path.split("/tutorials/features/", 1)[1].removesuffix(".html").replace("_", " ")
    if "/user_guide/feature_guide/" in path:
        return path.split("/user_guide/feature_guide/", 1)[1].removesuffix(".html").replace("_", " ")
    if "/user_guide/configuration/" in path:
        return path.split("/user_guide/configuration/", 1)[1].removesuffix(".html").replace("_", " ")
    if "/getting_started/" in path:
        return "Quick start"
    if path.endswith("/faqs.html"):
        return "FAQ"
    return "Official docs"


def evidence_cell(arg: dict) -> str:
    """Show the evidence itself, not a generic 'official source' link."""
    examples = arg.get("examples", [])
    if examples:
        example = examples[0]
        value = str(example["value"])
        if len(value) > 34:
            value = value[:31] + "…"
        label = source_label(example["source"])
        extra = f'<span class="evidence-more">+{len(examples) - 1}</span>' if len(examples) > 1 else ""
        return (f'<div class="evidence"><code class="evidence-value">{esc(value)}</code>'
                f'<a href="{esc(example["source"])}" target="_blank" rel="noopener">{esc(label)}</a>{extra}</div>')
    url = arg["sources"][0]
    return (f'<div class="evidence muted-evidence"><span>文档用法 · 源码定义</span>'
            f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(source_label(url))}</a></div>')


def build_engine_args(args):
    groups = {}
    for a in args:
        groups.setdefault(a["category"], []).append(a)
    sections = []
    for cat, items in groups.items():
        zh, en = CATEGORY_LABELS.get(cat, (cat, cat))
        rows = []
        for a in items:
            label = f'<a href="{a["arg"]}.html"><code>--{esc(a["arg"])}</code></a>' if a.get("detail_page") else f'<code>--{esc(a["arg"])}</code>'
            rows.append(f'<tr id="arg-{esc(a["arg"])}" data-search-row><td>{label}</td><td><code>{esc(a["type"])}</code></td><td><code>{esc(default_value(a["default"]))}</code></td><td>{esc(a["desc"]["zh"])}</td><td>{evidence_cell(a)}</td></tr>')
        sections.append(f'<section class="arg-category"><h2>{esc(zh)}</h2><div class="table-wrap"><table><thead><tr><th>参数</th><th>类型</th><th>默认</th><th>Ascend 语境</th><th>官方示例 / 来源</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></section>')
    body = f'''<header class="page-hero"><span class="section-label">111 evidenced CLI arguments</span><h1>引擎参数</h1><p>只收录官方 vllm-ascend 文档真实出现、且 vLLM 源码中存在的参数。类型与默认值来自源码，示例来自官方文档。</p><details class="evidence-explainer"><summary>如何读“官方示例 / 来源”</summary><p>示例值是官方教程在特定模型和部署场景中的用法，不是推荐默认值。点击来源模型可回到对应教程核验；有多个示例时，+N 表示当前参数还收录了其他场景。标记“文档用法 · 源码定义”表示该参数有官方使用证据，但未摘录具体示例值。</p></details></header><div class="filter-bar"><input type="search" data-table-filter aria-label="筛选引擎参数" placeholder="筛选 --参数、说明或类型…"><button data-search-open>全站搜索</button><output class="filter-count" data-table-count aria-live="polite"></output></div>{''.join(sections)}'''
    (OUT / "engine-args" / "index.html").write_text(page("引擎参数", body, section="engine"), encoding="utf-8")
    for a in args:
        if not a.get("detail_page"):
            continue
        source = SRC / "docs" / "engine-args" / f"{a['arg']}.md"
        if not source.exists():
            continue
        content = convert_markdown(source.read_text(encoding="utf-8"), doc_type="engine")
        examples = "".join(f'<li><code>{esc(e["value"])}</code> <a href="{esc(e["source"])}" target="_blank" rel="noopener">{esc(source_label(e["source"]))}</a></li>' for e in a.get("examples", []))
        example_html = f'<section class="example-values"><h2>官方文档中的取值</h2><ul>{examples}</ul></section>' if examples else ""
        body = f'''<header class="flag-hero"><div class="breadcrumbs"><a href="index.html">引擎参数</a></div><h1><code>--{esc(a['arg'])}</code></h1><p>{esc(a['desc']['zh'])}</p><div class="fact-grid"><div><small>类型</small><code>{esc(a['type'])}</code></div><div><small>默认值</small><code>{esc(default_value(a['default']))}</code></div><div><small>分类</small><strong>{esc(CATEGORY_LABELS.get(a['category'], (a['category'],))[0])}</strong></div></div></header><article class="doc-content">{content}</article>{example_html}'''
        (OUT / "engine-args" / f"{a['arg']}.html").write_text(page(f"--{a['arg']}", body, section="engine"), encoding="utf-8")


def acceptance_page():
    body = '''<header class="page-hero"><span class="section-label">Acceptance, not just startup</span><h1>验收与排障</h1><p>启动成功只证明配置通过了校验。是否值得开启，要用相同负载下的时延、吞吐、显存和质量共同回答。</p></header>
<section class="chapter"><div class="chapter-head"><span>01</span><div><h2>六步验收法</h2><p>任何性能开关都按同一口径比较，避免把拓扑、缓存或并发变化误认为开关收益。</p></div></div><ol class="acceptance-steps"><li><strong>固定基线</strong><p>模型、checkpoint、软件版本、NPU、TP/EP/PP、并发、输入输出长度、采样与缓存全部一致。</p></li><li><strong>先跑普通路径</strong><p>记录关闭特性的 TTFT、TPOT、mean/P99 ITL、E2EL、输出吞吐、显存和质量。</p></li><li><strong>只改一个变量</strong><p>单个开关，或一组有明确源码联动关系的开关。不要同时改 K、TP、图模式和模型。</p></li><li><strong>分开冷启动与稳态</strong><p>图捕获、预热和权重加载不能混入稳态 decode 结论。</p></li><li><strong>看完整指标</strong><p>TPOT 下降但吞吐下降并不矛盾；ITL 下降也可能只是每个输出事件携带的 Token 更少。</p></li><li><strong>保留回退</strong><p>记录最终配置、日志与质量结果；异常时只关闭本次变量，回到已验证基线。</p></li></ol></section>
<section class="chapter"><div class="section-heading"><h2>指标异常怎么读</h2></div><div class="table-wrap"><table><thead><tr><th>现象</th><th>优先怀疑</th><th>下一步</th></tr></thead><tbody><tr><td>AL 上升，TPOT 也上升</td><td>候选或验证成本增长快于有效推进</td><td>减小 K，检查 draft/verify profiler，保留质量门</td></tr><tr><td>TPOT 下降，输出吞吐下降</td><td>有效 batch 或显存容量下降</td><td>记录实际并发、抢占、draft 权重与图占用</td></tr><tr><td>TPOT 下降，P99 ITL 上升</td><td>输出更成簇，验证或调度存在长尾</td><td>同时看 mean/P99 ITL、输出事件 Token 数与前端聚合</td></tr><tr><td>配置被接受但无效果</td><td>派生覆盖、版本不支持、节点角色不符或静默回退</td><td>查启动日志、版本矩阵和当前版本源码读取点</td></tr><tr><td>升级后报未知键</td><td>键已移除、改名或收编到嵌套配置</td><td>查版本历史与迁移表，不要强行保留旧键</td></tr></tbody></table></div></section>
<section class="chapter"><div class="section-heading"><h2>验收指标计算器</h2><p>输入同一次流式请求的事件时间与 Token 数，区分输出事件间隔和每 Token 成本。</p></div><div class="metric-calculator"><label>TTFT（ms）<input type="number" id="metric-ttft" value="100" min="0" required></label><label>后续输出事件（ms / Token 数）<textarea id="metric-events" rows="4">140 / 3
180 / 1</textarea></label><button id="metric-run">计算</button><div id="metric-output" class="decision-result" aria-live="polite"></div><p class="small muted">首个事件视为 TTFT 时的 1 个 Token；后续每行是“相对请求开始的时间 / 本次事件 Token 数”。TPOT = (E2EL − TTFT) / (N−1)，mean ITL 只除以事件间隔数。</p></div></section>
<section class="chapter"><div class="section-heading"><h2>排障入口</h2></div><div class="topic-grid"><a class="topic-card" href="../topics/graphs-compilation.html"><div><h3>图模式与回退</h3><p>启动慢、capture 失败、首轮慢或图未命中。</p></div></a><a class="topic-card" href="../topics/pd-parallelism.html"><div><h3>PD 节点角色</h3><p>只在 P 或 D 一端报错，先核对部署形态。</p></div></a><a class="topic-card" href="../topics/runtime-guard.html"><div><h3>保留异常现场</h3><p>先报告，再 dump；不要一开始打开所有调试。</p></div></a><a class="topic-card" href="../../speculative-decoding/index.html"><div><h3>投机收益归因</h3><p>进入图鉴第 8–10 章，按 AL、ITL 与 profiler 排查。</p></div></a></div></section>'''
    (OUT / "guide" / "acceptance.html").write_text(page("验收与排障", body, section="acceptance"), encoding="utf-8")


def build_reference(flags):
    rows = []
    for f in flags:
        cells = "".join(f'<td class="version-cell {"yes" if f["version_support"].get(v) else "no"}">{"✓" if f["version_support"].get(v) else "—"}</td>' for v in VERSIONS)
        note = f.get("version_note", {}).get("zh", "")
        rows.append(f'<tr data-search-row><td><a href="../flags/{f["slug"]}.html"><code>{esc(f["key"])}</code></a></td>{cells}<td>{esc(note)}</td></tr>')
    body = f'''<header class="page-hero"><span class="section-label">Source-verified versions</span><h1>版本支持矩阵</h1><p>列名使用上游真实 tag。v0.32.0 与 v0.34.0 当前只有 rc tag；main 是移动的开发分支。</p></header><div class="callout"><strong>读表边界</strong><p>✓ 表示该版本源码中存在配置读取点；— 表示未引入或已移除。存在不等于当前模型与部署组合一定支持。</p></div><div class="filter-bar"><input type="search" data-table-filter aria-label="筛选版本矩阵" placeholder="筛选配置键或备注…"><output class="filter-count" data-table-count aria-live="polite"></output></div><div class="table-wrap"><table class="matrix"><thead><tr><th>配置键</th>{''.join(f'<th>{v}</th>' for v in VERSIONS)}<th>备注</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>'''
    (OUT / "reference" / "version-matrix.html").write_text(page("版本支持矩阵", body, section="reference"), encoding="utf-8")
    for slug, title, source_name in [("migration", "环境变量迁移", "migration.md"), ("version-history", "版本历史", "version-history.md"), ("env-vars", "环境变量", "env-vars.md")]:
        content = convert_markdown(read_doc(source_name))
        body = f'<header class="page-hero"><h1>{esc(title)}</h1></header><article class="doc-content">{content}</article>'
        (OUT / "reference" / f"{slug}.html").write_text(page(title, body, section="reference"), encoding="utf-8")


def build_guides():
    for slug, title, title_en, source_name in GUIDES:
        if slug == "acceptance":
            continue
        if source_name:
            content = convert_markdown(read_doc(source_name))
        else:
            content = '<p>按五个真实上游版本/tag检查每个配置键。完整矩阵由当前 YAML 数据生成，不再复制旧版静态表。</p><p><a href="../reference/version-matrix.html">打开版本支持矩阵</a></p>'
        body = f'<header class="page-hero"><span class="section-label">{esc(title_en)}</span><h1>{esc(title)}</h1></header><article class="doc-content">{content}</article>'
        (OUT / "guide" / f"{slug}.html").write_text(page(title, body, section="guide"), encoding="utf-8")
    # English source pages remain available as complete reference documents.
    for source_name in ["quick-start.en.md", "config-entry-points.en.md", "feature-topics.en.md", "migration.en.md", "version-matrix.en.md", "version-history.en.md", "env-vars.en.md", "contributing.en.md", "index.en.md"]:
        text = read_doc(source_name)
        if not text:
            continue
        content = convert_markdown(text, "en")
        content = content.replace('href="../guide/contributing.html"', 'href="contributing-en.html"')
        title_match = re.search(r"^title:\s*(.+)$", text, re.M)
        title = title_match.group(1) if title_match else source_name
        slug = source_name.replace(".en.md", "").replace("/", "-")
        body = f'<header class="page-hero"><span class="section-label">English reference</span><h1>{esc(title)}</h1><p>This is the preserved English reference. The interactive learning path is currently Chinese-first; structured defaults and versions are shared with the Chinese pages.</p></header><article class="doc-content">{content}</article>'
        (OUT / "guide" / f"{slug}-en.html").write_text(page(title, body, lang="en", section="guide"), encoding="utf-8")


def build_search_data(flags, args):
    docs = []
    pd_rules = {
        "kvpp": {"key": "enable_kvpp", "slug": "enable-kvpp", "goal": "KVPP 分摊 KV"},
        "recompute": {"key": "recompute_scheduler_enable", "slug": "recompute-scheduler-enable", "goal": "重计算调度"},
        "mlapo": {"key": "enable_mlapo", "slug": "enable-mlapo", "goal": "MLAPO"},
        "short": {"key": "short_request_first_config", "slug": "short-request-first-config", "goal": "短请求优先"},
    }
    by_key = {f["key"]: f for f in flags}
    for rule in pd_rules.values():
        flag = by_key[rule["key"]]
        rule["deployment"] = flag.get("deployment", {})
        rule["desc"] = flag["desc"]["zh"]
    for f in flags:
        supported_versions = " ".join(v for v, supported in f["version_support"].items() if supported)
        body = read_doc(f"flags/{f['slug']}.md")
        body = re.sub(r"```.*?```", " ", body, flags=re.S)
        body = re.sub(r"[#*`<>\[\]()|_-]", " ", body)
        docs.append({"title": f["key"], "subtitle": f["name"]["zh"], "text": f["desc"]["zh"] + " " + f["desc"]["en"] + " " + supported_versions + " " + body[:5000], "url": f"flags/{f['slug']}.html", "type": "flag", "status": f["status"]})
    for a in args:
        docs.append({"title": "--" + a["arg"], "subtitle": a["category"], "text": a["desc"]["zh"] + " " + a["desc"]["en"], "url": f"engine-args/{a['arg']}.html" if a.get("detail_page") else f"engine-args/index.html#arg-{a['arg']}", "type": "engine", "status": "active"})
    for t in TOPICS:
        docs.append({"title": t["title"], "subtitle": t["title_en"], "text": t["problem"] + " " + " ".join(t["keys"]), "url": f"topics/{t['slug']}.html", "type": "topic", "status": "active"})
    for slug, title, title_en, source_name in GUIDES:
        guide_text = read_doc(source_name) if source_name else ""
        guide_text = re.sub(r"```.*?```", " ", guide_text, flags=re.S)
        guide_text = re.sub(r"[#*`<>\[\]()|_-]", " ", guide_text)
        docs.append({"title": title, "subtitle": title_en, "text": title + " " + title_en + " " + guide_text[:5000], "url": f"guide/{slug}.html" if slug not in ("migration", "version-history") else f"reference/{slug}.html", "type": "guide", "status": "active"})
    docs.extend([
        {"title": "版本支持矩阵", "subtitle": "Version support matrix", "text": "版本矩阵 版本支持矩阵 五版本 支持 版本 v0.23.0 v0.30.0 v0.32.0rc1 v0.34.0rc1 main version matrix", "url": "reference/version-matrix.html", "type": "reference", "status": "active"},
        {"title": "环境变量", "subtitle": "Environment variables", "text": "环境变量 运行时 构建期 VLLM_ASCEND_ENABLE_BATCH_MEMCPY HCCL_SO_PATH migration env vars", "url": "reference/env-vars.html", "type": "reference", "status": "active"},
    ])
    payload = "window.ATLAS_DATA=" + json.dumps({"documents": docs, "versions": VERSIONS, "pdRules": pd_rules}, ensure_ascii=False, separators=(",", ":")) + ";"
    (OUT / "js" / "data.js").write_text(payload, encoding="utf-8")


def main():
    for directory in [OUT, OUT / "topics", OUT / "flags", OUT / "engine-args", OUT / "guide", OUT / "reference", OUT / "js"]:
        directory.mkdir(parents=True, exist_ok=True)
    (OUT / ".nojekyll").touch()
    flags = load_flags()
    args = load_engine_args()
    assert len(flags) == 74, f"expected 74 flags, got {len(flags)}"
    assert len(args) == 111, f"expected 111 engine args, got {len(args)}"
    (OUT / "index.html").write_text(build_home(flags, args), encoding="utf-8")
    build_topics(flags)
    build_flags(flags)
    build_engine_args(args)
    acceptance_page()
    build_reference(flags)
    build_guides()
    build_search_data(flags, args)
    shutil.copy2(ROOT / "data" / "engine-args.yaml", OUT / "engine-args.yaml")
    # Export directly from the active YAML source of truth. Never copy the
    # frozen handbook-v1 exports: they would drift on the next data edit.
    (OUT / "flags.json").write_text(json.dumps(flags, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "engine-args.json").write_text(json.dumps(args, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built feature-flag atlas: {len(flags)} flags, {len(args)} engine args, {len(TOPICS)} topics")


if __name__ == "__main__":
    main()
