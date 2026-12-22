#!/usr/bin/env python3
"""Post-deploy smoke test: fail on empty 200 responses and missing atlas pages."""
import sys
import time
import urllib.error
import urllib.request

BASE = "https://tanjiangshan.github.io/vllm-ascend-hub/"
PATHS = [
    "",
    "feature-flags/",
    "feature-flags/css/atlas.css",
    "feature-flags/js/atlas.js",
    "feature-flags/js/data.js",
    "feature-flags/flags/enable-kvpp.html",
    "feature-flags/topics/kv-reuse-pooling.html",
    "feature-flags/engine-args/index.html",
    "feature-flags/reference/version-matrix.html",
    "feature-flags/guide/acceptance.html",
    "feature-flags/guide/config-entry-points.html",
    "feature-flags/assets/fonts/noto-sans-sc/index.css",
    "speculative-decoding/",
]


def fetch(url):
    request = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "hub-smoke-test"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, len(response.read())
    except urllib.error.HTTPError as error:
        return error.code, 0


def main():
    pending = list(PATHS)
    for attempt in range(1, 7):
        failed = []
        for path in pending:
            status, size = fetch(BASE + path)
            if status != 200 or size == 0:
                failed.append((path, status, size))
        if not failed:
            print(f"DEPLOYED HUB OK: {len(PATHS)} pages/assets return non-empty content")
            return 0
        if attempt < 6:
            print(f"attempt {attempt}/6: {len(failed)} resource(s) not ready; retrying in 20s")
            time.sleep(20)
            pending = [path for path, _, _ in failed]
    for path, status, size in failed:
        print(f"FAIL {path}: HTTP {status}, {size} bytes")
    print("Re-run the Pages workflow to invalidate a broken cache entry; do not treat an empty 200 as success.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
