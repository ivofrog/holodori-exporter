"""Finds a newer holodori exporter release on GitHub.

The only request the app makes is to GitHub's latest-release API for this repository, when it opens.
"""
from __future__ import annotations

import json
import re
from urllib.parse import urlparse
from urllib.request import Request, urlopen

REPO = "ivofrog/holodori-exporter"
RELEASES_URL = f"https://github.com/{REPO}/releases/latest"
API_LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"
TIMEOUT = 8
USER_AGENT = "holodori-exporter-updater"


def parse_version(v: str) -> tuple[int, ...] | None:
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)", (v or "").strip())
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def is_newer(latest: str, current: str) -> bool:
    a, b = parse_version(latest), parse_version(current)
    if a is None or b is None:
        return False
    n = max(len(a), len(b))
    return a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))


def is_github_url(url: str) -> bool:
    p = urlparse(url)
    return p.scheme == "https" and p.hostname == "github.com"


def _get_bytes(url: str, timeout: float) -> bytes:
    """GET a URL. Uses curl_cffi (the library the app already uses for the game, with its own certificates),
    so it works even when Python can't find the system's certificates (common with python.org Python on macOS)."""
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT}
    try:
        from curl_cffi import requests as cffi_requests
    except ImportError:
        cffi_requests = None
    if cffi_requests is not None:
        r = cffi_requests.get(url, headers=headers, timeout=timeout)
        if r.status_code != 200:
            raise RuntimeError(f"GitHub answered {r.status_code}")
        return r.content
    with urlopen(Request(url, headers=headers), timeout=timeout) as r:
        return r.read()


def fetch_latest(timeout: float = TIMEOUT) -> dict | None:
    """The latest published release ({'version', 'url'}), or None if it can't be checked."""
    try:
        data = json.loads(_get_bytes(API_LATEST, timeout).decode("utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict) or data.get("draft") or data.get("prerelease"):
        return None
    version = str(data.get("tag_name") or "").lstrip("v")
    if parse_version(version) is None:
        return None
    url = data.get("html_url") or RELEASES_URL
    return {"version": version, "url": url if is_github_url(url) else RELEASES_URL}
