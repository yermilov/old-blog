#!/usr/bin/env python3
"""Rewrite absolute paths in the rendered Grain output to live under /old-blog/.

Run from the repo root:
    python3 scripts/rewrite-paths.py

Idempotent: safe to run multiple times.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PREFIX = "/old-blog"
ROOT = Path(__file__).resolve().parent.parent

EXTENSIONS = {".html", ".xml", ".css", ".js", ".txt"}

OWN_FIRST_SEGMENTS = {
    "", "blog", "archives", "categories", "page", "images",
    "stylesheets", "javascripts", "atom.xml", "robots.txt", "assets",
}

ATTR_PATTERN = re.compile(
    r'((?:href|src|action|content|poster|cite|formaction)=)'
    r'(["\'])'
    r'(/(?!/)[^"\']*)'
    r'\2',
    re.IGNORECASE,
)
CSS_URL_PATTERN = re.compile(r'url\(\s*(["\']?)(/(?!/)[^)"\']*)\1\s*\)')
ABSOLUTE_PATTERN = re.compile(r'https://yermilov\.github\.io(/[^\s"\'<>)]*)?')
ID_PATTERN = re.compile(r'<id>(/(?!/)[^<]*)</id>')


def already_prefixed(path: str) -> bool:
    return path == PREFIX or path.startswith(PREFIX + "/")


def rewrite_attr(m: re.Match) -> str:
    path = m.group(3)
    if already_prefixed(path):
        return m.group(0)
    return f"{m.group(1)}{m.group(2)}{PREFIX}{path}{m.group(2)}"


def rewrite_css_url(m: re.Match) -> str:
    path = m.group(2)
    if already_prefixed(path):
        return m.group(0)
    return f"url({m.group(1)}{PREFIX}{path}{m.group(1)})"


def rewrite_absolute(m: re.Match) -> str:
    path = m.group(1) or ""
    if already_prefixed(path):
        return m.group(0)
    first = re.split(r"[?#/]", path.lstrip("/"), maxsplit=1)[0]
    if first not in OWN_FIRST_SEGMENTS:
        return m.group(0)
    return f"https://yermilov.github.io{PREFIX}{path}"


def rewrite_id(m: re.Match) -> str:
    path = m.group(1)
    if already_prefixed(path):
        return m.group(0)
    return f"<id>{PREFIX}{path}</id>"


def rewrite(content: str) -> str:
    content = ATTR_PATTERN.sub(rewrite_attr, content)
    content = CSS_URL_PATTERN.sub(rewrite_css_url, content)
    content = ABSOLUTE_PATTERN.sub(rewrite_absolute, content)
    content = ID_PATTERN.sub(rewrite_id, content)
    return content


def main() -> int:
    changed = 0
    scanned = 0
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in EXTENSIONS:
            continue
        if ".git" in path.parts or "scripts" in path.parts:
            continue
        scanned += 1
        original = path.read_text(encoding="utf-8")
        rewritten = rewrite(original)
        if rewritten != original:
            path.write_text(rewritten, encoding="utf-8")
            changed += 1
    print(f"Scanned {scanned} files, rewrote {changed}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
