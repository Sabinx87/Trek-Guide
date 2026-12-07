"""Automatic quality checks for the website (run by GitHub Actions on every push).

Checks every HTML page in public/ for broken internal links, valid JSON-LD schema,
<title>, meta description, canonical, exactly one <h1>, and checks that sitemap.xml
matches the real pages. Orphan pages (no links pointing to them) are warnings only.

Run locally from the repo root:  python tools/check_site.py
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

ROOT = pathlib.Path(__file__).resolve().parent.parent / "public"
SKIP_SCHEMES = ("http:", "https:", "mailto:", "tel:", "javascript:", "data:")
NO_SITEMAP = {"404.html"}

errors: list[str] = []
warnings: list[str] = []


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.jsonld: list[str] = []
        self.h1 = 0
        self.title = ""
        self.description = None
        self.canonical = None
        self.robots_noindex = False
        self._in_jsonld = False
        self._in_title = False
        self._buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("a", "link") and a.get("href"):
            if tag == "link" and a.get("rel") == "canonical":
                self.canonical = a["href"]
            elif tag == "a" or a.get("rel") == "stylesheet":
                self.links.append(a["href"])
        if tag in ("img", "script") and a.get("src"):
            self.links.append(a["src"])
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld, self._buf = True, []
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "meta":
            if a.get("name") == "description":
                self.description = a.get("content", "")
            if a.get("name") == "robots" and "noindex" in a.get("content", ""):
                self.robots_noindex = True

    def handle_endtag(self, tag):
        if tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._buf))
            self._in_jsonld = False
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_jsonld:
            self._buf.append(data)
        if self._in_title:
            self.title += data


def resolve(page: pathlib.Path, href: str) -> pathlib.Path | None:
    """Turn a link on `page` into a file path inside public/, or None to skip it."""
    if href.startswith(SKIP_SCHEMES) or href.startswith("#"):
        return None
    path = unquote(urlparse(href).path)
    if not path:
        return None
    target = ROOT / path.lstrip("/") if path.startswith("/") else (page.parent / path)
    target = target.resolve()
    if target.is_dir():
        target = target / "index.html"
    elif not target.exists() and target.suffix == "" and target.with_suffix(".html").exists():
        target = target.with_suffix(".html")  # clean URLs like /about
    return target


def rel(p: pathlib.Path) -> str:
    return p.relative_to(ROOT).as_posix()


def main() -> int:
    pages = sorted(ROOT.rglob("*.html"))
    linked_to: set[pathlib.Path] = set()

    for page in pages:
        name = rel(page)
        parser = PageParser()
        parser.feed(page.read_text(encoding="utf-8"))

        for href in parser.links:
            target = resolve(page, href)
            if target is None:
                continue
            if not target.exists():
                errors.append(f"{name}: broken link -> {href}")
            elif target != page:
                linked_to.add(target)

        for i, block in enumerate(parser.jsonld, 1):
            try:
                json.loads(block)
            except json.JSONDecodeError as e:
                errors.append(f"{name}: invalid JSON-LD schema block {i} ({e.msg}, line {e.lineno})")

        if not parser.title.strip():
            errors.append(f"{name}: missing <title>")
        if not parser.robots_noindex:
            if not parser.description:
                errors.append(f"{name}: missing meta description")
            if not parser.canonical:
                errors.append(f"{name}: missing canonical link")
        if parser.h1 != 1:
            errors.append(f"{name}: has {parser.h1} <h1> tags (should be exactly 1)")

    sitemap = ROOT / "sitemap.xml"
    if not sitemap.exists():
        errors.append("sitemap.xml is missing")
    else:
        locs = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text(encoding="utf-8"))
        in_sitemap: set[pathlib.Path] = set()
        for loc in locs:
            path = urlparse(loc).path or "/"
            target = ROOT / path.lstrip("/")
            if path.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                errors.append(f"sitemap.xml: listed page does not exist -> {loc}")
            in_sitemap.add(target.resolve())
        for page in pages:
            if rel(page) not in NO_SITEMAP and page.resolve() not in in_sitemap:
                errors.append(f"sitemap.xml: page not listed -> {rel(page)}")

    home = (ROOT / "index.html").resolve()
    for page in pages:
        p = page.resolve()
        if p != home and rel(page) not in NO_SITEMAP and p not in linked_to:
            warnings.append(f"{rel(page)}: no other page links to it (orphan page)")

    print(f"Checked {len(pages)} pages in public/\n")
    for w in warnings:
        print(f"WARNING  {w}")
    unique_errors = list(dict.fromkeys(errors))
    for e in unique_errors:
        print(f"ERROR    {e}")
    if unique_errors:
        print(f"\nFAILED: {len(unique_errors)} error(s). Fix them before deploying.")
        return 1
    print("\nPASSED: no errors found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())