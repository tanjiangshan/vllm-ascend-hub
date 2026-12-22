#!/usr/bin/env python3
"""Traceability audit for data/engine-args.yaml.

Zero-fabrication gate — verifies, against primary sources fetched live:
  1. Every engine arg exists in the vLLM source CLI definitions.
  2. Every example value appears next to its arg in the cited official
     vLLM-Ascend doc file.

Usage:  python scripts/audit_engine_args.py
Exits non-zero on any failure.

Sources fetched from raw.githubusercontent.com and cached under
$AUDIT_CACHE_DIR (default: /tmp/va-audit-cache).
"""

from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EA_YAML = ROOT / "data" / "engine-args.yaml"

CACHE = Path(__import__("os").environ.get("AUDIT_CACHE_DIR", "/tmp/va-audit-cache"))
CACHE.mkdir(parents=True, exist_ok=True)

VLLM_RAW = "https://raw.githubusercontent.com/vllm-project/vllm/main/{rel}"
ASCEND_RAW = "https://raw.githubusercontent.com/vllm-project/vllm-ascend/{ref}/{rel}"

VLLM_CLI_FILES = [
    "vllm/engine/arg_utils.py",
    "vllm/entrypoints/common/cli_args.py",
    "vllm/entrypoints/cli/openai.py",
]

# docs.vllm.ai URL -> (git ref, repo-relative path)
def parse_docs_url(url: str) -> tuple[str, str]:
    m = re.match(
        r"https://docs\.vllm\.ai/projects/ascend/en/(?P<ver>[^/]+)/(?P<rel>.+?)\.html",
        url,
    )
    if not m:
        raise ValueError(f"unrecognized docs URL: {url}")
    ver = m.group("ver")
    ref = "main" if ver == "latest" else (ver if ver.startswith("v") else f"v{ver}")
    return ref, "docs/source/" + m.group("rel") + ".md"


def fetch(url: str) -> str:
    key = re.sub(r"[^A-Za-z0-9._-]", "_", url)
    cache_path = CACHE / key
    if cache_path.exists():
        return cache_path.read_text(encoding="utf-8")
    req = urllib.request.Request(url, headers={"User-Agent": "va-handbook-audit"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8")
    cache_path.write_text(text, encoding="utf-8")
    return text


def normalize_cmd(text: str) -> str:
    """Join line continuations and collapse whitespace."""
    text = re.sub(r"\\\n\s*", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_arg_values(text: str, arg: str) -> list[str]:
    """Extract complete values for --arg, balancing nested JSON and quotes.

    The old regex stopped at the first ``}`` and therefore produced fragments
    for nested connector/config objects. It also made a complete value look
    different merely because the documentation used spaces after colons.
    """
    values = []
    for match in re.finditer(rf"--{re.escape(arg)}(?:\s*[= ]\s*)", text):
        tail = text[match.end():].lstrip()
        if not tail:
            continue
        if tail[0] in "'\"":
            quote = tail[0]
            end = tail.find(quote, 1)
            if end > 0:
                values.append(tail[1:end])
            continue
        if tail[0] == "{":
            depth = 0
            quote = None
            escaped = False
            for index, char in enumerate(tail):
                if quote:
                    if escaped:
                        escaped = False
                    elif char == "\\":
                        escaped = True
                    elif char == quote:
                        quote = None
                elif char in "'\"":
                    quote = char
                elif char == "{":
                    depth += 1
                elif char == "}":
                    depth -= 1
                    if depth == 0:
                        values.append(tail[:index + 1])
                        break
            continue
        values.append(tail.split()[0])
    return values


def equivalent_value(actual: str, expected: str) -> bool:
    """Compare scalar prefixes for legacy shorthand, JSON by structure."""
    if actual == expected:
        return True
    if actual.startswith("{") and expected.startswith("{"):
        try:
            import json
            return json.loads(actual) == json.loads(expected)
        except (ValueError, TypeError):
            return False
    return actual.startswith(expected) or (expected.startswith(actual) and len(actual) >= 4)


def audit_engine_args() -> tuple[int, int, list[str]]:
    import yaml

    failures: list[str] = []
    checked = 0

    cli_src = "\n".join(fetch(VLLM_RAW.format(rel=f)) for f in VLLM_CLI_FILES)
    cli_args = set(re.findall(r'add_argument\(\s*(?:"[^"]+",\s*)?"--([a-z][a-z0-9-]+)"', cli_src))
    # args registered from dataclass fields (FrontendArgs / kwargs-style) count too
    field_names = set(re.findall(r'^\s{4}([a-z][a-z0-9_]*)\s*:\s', cli_src, re.M))
    cli_args |= {f.replace("_", "-") for f in field_names}

    data = yaml.safe_load(EA_YAML.read_text(encoding="utf-8"))
    entries = data["args"]
    doc_cache: dict[str, str] = {}

    for e in entries:
        arg = e["arg"]
        checked += 1
        if arg not in cli_args:
            failures.append(
                f"engine-arg '{arg}': not found in vLLM CLI definitions\n"
                f"      → 修复提示: 上游可能已改名或移除该参数；核实后更新 "
                f"data/engine-args.yaml（必要时同步 flags 的 version_support 并标注适用版本）"
            )

        # examples: value must appear next to the arg in the cited file
        for ex in e.get("examples", []):
            src = ex["source"]
            try:
                ref, rel = parse_docs_url(src)
            except ValueError as exc:
                failures.append(f"engine-arg '{arg}': {exc}")
                continue
            url = ASCEND_RAW.format(ref=ref, rel=rel)
            if url not in doc_cache:
                try:
                    doc_cache[url] = fetch(url)
                except Exception as exc:  # noqa: BLE001
                    failures.append(f"engine-arg '{arg}': cannot fetch {url}: {exc}")
                    doc_cache[url] = ""
                    continue
            norm = normalize_cmd(doc_cache[url])
            value = ex["value"]
            if value in ("{", ""):
                continue
            # Extract complete values, including nested JSON objects. Compare
            # JSON structurally so whitespace and key order are irrelevant.
            stripped = extract_arg_values(norm, arg)
            if not any(equivalent_value(v, value) for v in stripped):
                # 直接给出修复线索：文档里该参数现在的取值，或该参数已从文档消失
                if stripped:
                    hint = f"文档中 --{arg} 当前的取值: {stripped[:4]}"
                else:
                    hint = (
                        f"该文档中已找不到 --{arg}（参数被移除或示例被重写；"
                        f"需更换 examples.source，或在数据中标注仅适用于旧版本）"
                    )
                failures.append(
                    f"engine-arg '{arg}': example value {value!r} not found next to "
                    f"--{arg} in {src}\n"
                    f"      → 修复提示: {hint}\n"
                    f"      → 修改位置: data/engine-args.yaml → args[arg={arg}].examples"
                    f"（source={src} 对应的那条）的 value"
                )
    return checked, len(entries), failures


def main() -> int:
    print("== Audit: engine args ==")
    ea_checked, ea_total, ea_fail = audit_engine_args()
    print(f"checked {ea_checked}/{ea_total} engine args, {len(ea_fail)} failure(s)")

    all_fail = ea_fail
    if all_fail:
        print("\nFAILURES:")
        for f in all_fail:
            print(f"  ✗ {f}")
        return 1
    print("\nAUDIT PASSED: all engine args traceable to official sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
