#!/usr/bin/env python3
"""Check the built site before it is published.

    python3 build.py && python3 check_site.py

Reads every page under site/ and fails if:
  * a link or a picture points at a file that is not there,
  * a link points at a #section that the page it goes to does not have,
  * a page does not have exactly one h1,
  * an em-dash has crept into the pages, the theme or the Markdown that this
    repository writes itself (a trainer's own text under sessions/ is left as it is).

A web page that a trainer made, copied as it is under site/sessions/ (such as
P5_guide.html), is one of their files to open, not a page of this site, and is
not read.

Links to other websites are not fetched: that would make the check depend on
the network, and a slow site is not a broken course.
"""

from __future__ import annotations

import sys
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
SITE = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "site")
EM_DASH = chr(0x2014)
# "Edit this page on GitHub": what follows the branch must be a file of this repository
EDIT = re.compile(r"^https://github\.com/[^/]+/[^/]+/edit/[^/]+/(.+)$")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "h1":
            self.h1 += 1
        for attr in ("href", "src"):
            if a.get(attr) is not None:
                self.links.append((attr, a[attr]))


def target_file(page: Path, href: str) -> Path | None:
    parts = urlsplit(href)
    if parts.scheme or parts.netloc or href.startswith(("mailto:", "javascript:", "data:")):
        return None
    if not parts.path:
        return page
    path = (page.parent / unquote(parts.path)).resolve()
    if href.split("#")[0].endswith("/") or path.is_dir():
        path = path / "index.html"
    return path


def main() -> int:
    if not SITE.is_dir():
        print(f"{SITE.name}/ is missing: run python3 build.py first")
        return 1
    pages: dict[Path, Page] = {}
    theirs = SITE / "sessions"   # a trainer's own web page, offered as a file
    for f in sorted(SITE.rglob("*.html")):
        if f.name == "404.html":
            continue  # its links are rebased at run time, see build.py
        if theirs in f.parents:
            continue
        p = Page()
        p.feed(f.read_text(encoding="utf-8"))
        pages[f.resolve()] = p

    problems: list[str] = []
    checked = 0
    for f, p in pages.items():
        rel = f.relative_to(SITE.resolve())
        if p.h1 != 1:
            problems.append(f"{rel}: {p.h1} h1 headings, expected one")
        for attr, href in p.links:
            edit = EDIT.match(href)
            if edit:
                checked += 1
                if not (ROOT / unquote(edit.group(1))).is_file():
                    problems.append(f"{rel}: its edit link goes to {unquote(edit.group(1))}, "
                                    "which is not in the repository")
                continue
            target = target_file(f, href)
            if target is None:
                continue
            checked += 1
            if not target.exists():
                problems.append(f"{rel}: {attr}={href!r} goes nowhere")
                continue
            frag = urlsplit(href).fragment
            if frag and target in pages and frag not in pages[target].ids:
                problems.append(f"{rel}: {href!r}: no #{frag} on that page")

    # Em-dashes: in what this repository writes itself. A page built from a
    # trainer's own Markdown under sessions/ carries that trainer's text as it
    # is, so it is not checked, and neither is the search index, which quotes it.
    authored = {f for f in SITE.rglob("*.html") if "data-authored=" in f.read_text(encoding="utf-8")}
    sources = [*ROOT.glob("docs/**/*.md"), *ROOT.glob("guides/**/*.md"), *ROOT.glob("theme/*.*"),
               ROOT / "site.toml", ROOT / "build.py", ROOT / "art.py", ROOT / "sync_guides.py",
               ROOT / "import_drive.py", ROOT / "README.md", ROOT / "MAINTAINING.md",
               ROOT / "strains.py", ROOT / "pictures.py", ROOT / "card.py", ROOT / "sessions" / "README.md",
               *(f for f in SITE.rglob("*.html") if f not in authored and theirs not in f.parents)]
    for f in sources:
        if not f.is_file() or f.suffix in {".woff2", ".svg", ".png"}:
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if EM_DASH in line:
                problems.append(f"{f.relative_to(ROOT)}:{n}: em-dash")

    for line in problems:
        print(line)
    print(f"{len(pages)} pages, {checked} internal links checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
