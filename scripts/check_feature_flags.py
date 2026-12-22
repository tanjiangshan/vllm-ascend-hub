#!/usr/bin/env python3
"""Validate the generated atlas without network access."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "feature-flags"


class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.assets = []
        self.ids = set()
        self.title = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag in ("script", "img", "link"):
            url = attrs.get("src") or attrs.get("href")
            if url:
                self.assets.append(url)


def main():
    errors = []
    parsed = {}
    html_files = sorted(SITE.rglob("*.html"))
    for path in html_files:
        parser = Inspector()
        text = path.read_text(encoding="utf-8")
        parser.feed(text)
        parsed[path] = parser
        if re.search(r'href="[^"]*\.md(?:[#"])', text):
            errors.append(f"{path.relative_to(SITE)}: legacy .md link")
        if re.search(r'(?:src|href)="https?://', text) and re.search(r'<(?:script|img|link)\b[^>]*(?:src|href)="https?://', text):
            errors.append(f"{path.relative_to(SITE)}: remote runtime dependency")
        for asset in parser.assets:
            if asset.startswith(("http://", "https://", "data:", "#")):
                continue
            target = (path.parent / unquote(urlsplit(asset).path)).resolve()
            if not target.exists():
                errors.append(f"{path.relative_to(SITE)}: missing asset {asset}")
            elif target.is_file() and target.stat().st_size == 0:
                errors.append(f"{path.relative_to(SITE)}: empty asset {asset}")
    for path, parser in parsed.items():
        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:", "javascript:")):
                continue
            parts = urlsplit(href)
            target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                errors.append(f"{path.relative_to(SITE)}: dead link {href}")
                continue
            if parts.fragment and target.suffix == ".html":
                target_parser = parsed.get(target)
                if target_parser is None:
                    target_parser = Inspector()
                    target_parser.feed(target.read_text(encoding="utf-8"))
                    parsed[target] = target_parser
                if parts.fragment not in target_parser.ids:
                    errors.append(f"{path.relative_to(SITE)}: missing anchor {href}")
    expected = {
        "flag pages": len(list((SITE / "flags").glob("*.html"))) - 1,
        "topic pages": len(list((SITE / "topics").glob("*.html"))) - 1,
    }
    if expected["flag pages"] != 74:
        errors.append(f"expected 74 flag pages, got {expected['flag pages']}")
    if expected["topic pages"] != 9:
        errors.append(f"expected 9 topic pages, got {expected['topic pages']}")
    # Every flag must be reachable from at least one learning path, and every
    # referenced key must exist. Page counts alone do not catch orphan flags.
    sys.path.insert(0, str(ROOT / "scripts"))
    from atlas_content import TOPICS
    import yaml
    flag_keys = {p.stem for p in (ROOT / "data" / "flags").glob("*.yaml")}
    topic_keys = {key for topic in TOPICS for key in topic["keys"]}
    for key in sorted(flag_keys - topic_keys):
        errors.append(f"flag has no topic: {key}")
    for key in sorted(topic_keys - flag_keys):
        errors.append(f"topic references unknown flag: {key}")
    data = (SITE / "js" / "data.js").read_text(encoding="utf-8")
    payload = json.loads(data[len("window.ATLAS_DATA="):-1])
    if len(payload["documents"]) < 190:
        errors.append("search index is incomplete")
    for doc in payload["documents"]:
        target = SITE / doc["url"].split("#", 1)[0]
        if not target.exists():
            errors.append(f"search URL missing: {doc['url']}")
        elif "#" in doc["url"]:
            anchor = doc["url"].split("#", 1)[1]
            if f'id="{anchor}"' not in target.read_text(encoding="utf-8"):
                errors.append(f"search anchor missing: {doc['url']}")
    print(f"Checked {len(html_files)} HTML pages; search documents: {len(payload['documents'])}")
    if errors:
        print(f"FAILED: {len(errors)} issue(s)")
        for error in errors[:100]:
            print(" -", error)
        return 1
    print("ATLAS STATIC CHECKS OK: links, anchors, local assets, counts and offline dependencies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
