#!/usr/bin/env python3
"""Guard the *deployed* site against silent CDN/Pages breakage.

``check_search_index.py`` validates the local ``site/`` directory, so it can
only catch build-side faults. This script checks the opposite end: the bytes
GitHub Pages actually serves. The failure mode it exists for is real — the site
once shipped HTML whose ``assets/javascripts/bundle.*.min.js`` returned
``HTTP 200`` with ``content-length: 0`` from the Fastly/origin cache. Every
build step passed, the Pages deployment reported success, and visitors got a
blank page because Material's bundle never executed.

So the rule is: fetch the pages, then require every same-origin stylesheet and
script they reference to come back non-empty. A zero-byte 200 is worse than a
404 — browsers treat it as success, so nothing in the page surfaces an error.

Run after deployment, against the live URL:

    python scripts/check_deployed_site.py

Exits non-zero on the first failure with a fix hint, so it can gate a workflow
step. Retries within a short window, because a freshly pushed deploy needs a
moment for Pages to invalidate the previous cache entries.
"""

import argparse
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin

SITE_URL = "https://tanjiangshan.github.io/vllm-ascend-feature-flag-handbook/"

# Pages are checked in order; the first needs to render the full theme shell.
PAGES = ["", "flags/", "en/"]

# Always probe the search index even though no page tags it as a script:
# Material fetches it lazily on first search, so a broken index is invisible
# until someone types into the box.
REQUIRED_PATHS = ["search/search_index.json"]

RETRIES = 6
RETRY_DELAY = 20  # seconds; ~2 minutes total for CDN invalidation to land


class AssetCollector(HTMLParser):
    """Collect stylesheet/script URLs referenced by a rendered page."""

    def __init__(self) -> None:
        super().__init__()
        self.assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "link" and attr.get("href") and attr.get("rel") == "stylesheet":
            self.assets.append(attr["href"])
        elif tag == "script" and attr.get("src"):
            self.assets.append(attr["src"])


def fetch(url: str) -> tuple[int, int, str]:
    """Return (status, byte length, content type) for a URL."""
    request = urllib.request.Request(
        url, headers={"Cache-Control": "no-cache", "Pragma": "no-cache"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            return response.status, len(body), response.headers.get("content-type", "")
    except urllib.error.HTTPError as error:
        return error.code, 0, error.headers.get("content-type", "")


def fetch_html(url: str) -> str:
    """Return the page body as text (the bytes were already fetched once)."""
    request = urllib.request.Request(
        url, headers={"Cache-Control": "no-cache", "Pragma": "no-cache"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def collect_referenced_assets(site_url: str) -> list[str]:
    """Resolve every same-origin CSS/JS URL referenced from the pages."""
    found: list[str] = []
    for page in PAGES:
        page_url = urljoin(site_url, page)
        try:
            html = fetch_html(page_url)
        except urllib.error.HTTPError as error:
            raise SystemExit(
                f"DEPLOYED SITE CHECK FAILED: page {page_url} returned "
                f"HTTP {error.code}.\n"
                "Fix: re-run the deploy workflow (Actions -> Deploy docs to "
                "GitHub Pages -> Run workflow), then retry."
            )
        parser = AssetCollector()
        parser.feed(html)
        for href in parser.assets:
            url = urljoin(page_url, href)
            if url.startswith(site_url) and url not in found:
                found.append(url)
    return found


def check_urls(urls: list[str]) -> list[str]:
    """Fetch each URL, retrying the whole batch once per empty/error result."""
    pending = list(urls)
    for attempt in range(1, RETRIES + 1):
        failures: list[str] = []
        still_pending: list[str] = []
        for url in pending:
            status, length, content_type = fetch(url)
            if status == 200 and length > 0:
                continue
            still_pending.append(url)
            if attempt == RETRIES:
                if status == 200 and length == 0:
                    failures.append(
                        f"  {url}\n    HTTP 200 but 0 bytes — the Pages cache "
                        "served an empty body (browsers treat this as success, "
                        "so the page renders blank)"
                    )
                else:
                    failures.append(f"  {url}\n    HTTP {status}, {length} bytes")
        if not still_pending:
            return []
        if failures:
            return failures
        pending = still_pending
        print(
            f"  attempt {attempt}/{RETRIES}: {len(pending)} asset(s) not ready, "
            f"retrying in {RETRY_DELAY}s..."
        )
        time.sleep(RETRY_DELAY)
    return [f"  {url}\n    still failing after {RETRIES} attempts" for url in pending]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--site-url",
        default=SITE_URL,
        help=f"deployed site root (default: {SITE_URL})",
    )
    args = parser.parse_args()
    site_url = args.site_url.rstrip("/") + "/"

    print(f"Checking deployed site: {site_url}")
    urls = collect_referenced_assets(site_url)
    urls += [urljoin(site_url, path) for path in REQUIRED_PATHS]

    # Dedupe while preserving order.
    urls = list(dict.fromkeys(urls))
    print(f"  {len(urls)} asset(s) referenced by the pages")

    failures = check_urls(urls)
    if failures:
        print("DEPLOYED SITE CHECK FAILED: built pages reference assets that do "
              "not serve non-empty content:\n" + "\n".join(failures))
        print(
            "\nFix: this is a GitHub Pages cache fault, not a content bug — "
            "gh-pages holds the correct bytes. Re-run the deploy workflow "
            "(gh workflow run deploy.yml) to rewrite the branch and invalidate "
            "the cache. If it persists, toggle Settings -> Pages source "
            "(branch -> Actions) to force a full rebuild."
        )
        sys.exit(1)

    print(f"DEPLOYED SITE OK: all {len(urls)} assets serve non-empty content")


if __name__ == "__main__":
    main()
