#!/usr/bin/env python3
"""Build the course site into site/.

    python3 build.py            build into site/
    python3 build.py --serve    build, then serve it on http://127.0.0.1:8000
    python3 build.py --all      build with every session open, to read them all
    python3 build.py --date 2026-12-16    build the site as it is on that day

Three things make the site:

  site.toml    the sixteen sessions (when, who, what) and the order of the pages
  sessions/    one folder per session; whatever is in it is the page of the session:
               Markdown becomes the guide, slide decks and PDFs become the slides
  docs/        the few pages written for the site itself, in Markdown

A practical whose guide is in guides/ (see sync_guides.py) is built from that
guide, with the converter the guide was tested with.

The look and the behaviour live in theme/ and the drawings in art.py. There is
no framework and no template engine: one HTML shell is filled in for every
page, so what you see in this file is what gets published. A link to a page or
a picture that does not exist stops the build, and check_site.py then reads the
built site and checks every link and every #anchor in it.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import fnmatch
import hashlib
import html
import io
import json
import posixpath
import re
import shutil
import struct
import sys
import tomllib
import zipfile
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote

import markdown
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor
from pymdownx import slugs

import art

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
SESSIONS = ROOT / "sessions"
THEME = ROOT / "theme"
GUIDES = ROOT / "guides"
OUT = ROOT / "site"
SLIDES = ROOT / "slides"
DATA = ROOT / "data"       # the tables of strains, written by strains.py
LIGHT = ROOT / "light"     # lighter copies of the heavy pictures of the guides, written by pictures.py      # the decks of sessions/, drawn as pictures by slides.py

THEME_FILES = ["style.css", "app.js", "favicon.svg", "logo.svg", "logo-full.svg", "logo-full-dark.svg", "card.png",
               "fonts/fira-sans-400.woff2", "fonts/fira-sans-500.woff2",
               "fonts/fira-mono-500.woff2", "fonts/source-serif-700.woff2",
               "fonts/Fira-OFL.txt", "fonts/SourceSerif4-OFL.md"]

DECKS = {".pptx": "PowerPoint", ".ppt": "PowerPoint", ".pdf": "PDF", ".key": "Keynote",
         ".odp": "OpenDocument"}
# a guide made as one web page by its trainers: opened as it is, never drawn
PAGES = {".html": "HTML"}
FILE_KINDS = {".md": "Markdown", ".zip": "ZIP", ".xlsx": "Excel", ".tsv": "TSV", **DECKS, **PAGES}
MINUTES = {"theory": 75, "practical": 105}
KIND = {"T": "theory", "P": "practical"}
# what a page written by a trainer must not carry: it would run in the reader's browser
UNSAFE = re.compile(r"<\s*(script|iframe|object|embed|style)\b|\son[a-z]+\s*=|javascript:", re.I)
CONTENTS_HEADING = re.compile(r"^#{2,3}\s+(table of contents|contents)\s*$", re.I)
LIST_LINE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
# a block of commands, to copy and run; a block of what comes out is language-text
COMMANDS = re.compile(r'<div class="language-(?!text")[\w-]+ highlight">.*?</pre></div>', re.S)
# a heading of a Markdown page, with the anchor the toc extension gave it
MD_HEADING = re.compile(r'<h([23]) id="([^"]+)">(.*?)</h\1>', re.S)
# the name of a file or a run that a reader can put in place of the example (site.toml "inputs")
INPUT_NAME = re.compile(r"[A-Za-z0-9._-]+")


# ------------------------------------------------------------------ model --

@dataclass
class Page:
    file: str                    # for a page of docs/: its path there, "before/data.md"
    nav: str                     # the label in the menus
    section: dict
    url: str = ""                # "", "day-1/", "day-1/practical-1/", "day-1/practical-2/part-2/"
    title: str = ""
    body: str = ""
    toc: list = field(default_factory=list)
    kind: str = "page"           # home, day, theory, practical, page
    number: str = ""             # "5": Theory 5 and Practical 5 are the fifth stop of the week
    name: str = ""               # the title in the page header
    start: str = ""              # ISO date-time, for the "now" strip
    end: str = ""
    owners: list = field(default_factory=list)
    icon: str = ""               # the icon beside it on the home page
    session: dict | None = None  # its entry in site.toml, for a session
    stop: dict | None = None     # the stop of the week it belongs to
    part: int = 0                # 2, 3 ...: a later part of a practical in several parts
    parts: list = field(default_factory=list)   # the pages of every part, the first one included
    part_title: str = ""         # the title its author gave it, from its Markdown or its guide
    part_name: str = ""          # the name of its file, for a practical in several parts
    material: str = ""           # its original files, to download
    state: str = ""              # what it has: "Guide", "Slides", "Notes", or "" for nothing yet
    open: bool = True            # shown in this build (see "opens" in site.toml)
    authored: str = ""           # the file under sessions/ its text comes from
    rail: list = field(default_factory=list)    # the parts of a guide, for its side list
    search: list = field(default_factory=list)  # (anchor, heading, text) for the search
    folder_token: str = ""       # the word its commands use for the reader's folder
    steps: list = field(default_factory=list)   # the headings of a trainer's guide a reader can tick
    home: str = ""               # a page of docs/ with a box on the home page: what the box says


def beside(page: Path) -> list[Path]:
    """The files in the same folder tree that an HTML file loads or links to, such as its script."""
    text = page.read_text(encoding="utf-8", errors="replace")
    out = []
    for target in re.findall(r"""(?:src|href)\s*=\s*["']([^"'#?]+)""", text):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("/"):
            continue
        f = (page.parent / unquote(target)).resolve()
        if f.is_file() and page.parent.resolve() in f.parents and f.suffix.lower() not in (".md",):
            out.append(f)
    return out


def url_of(file: str) -> str:
    """docs path -> site URL, with a directory per page."""
    if file == "index.md":
        return ""
    stem = file[:-3]
    if stem.endswith("/index"):
        return stem[: -len("index")]
    return stem + "/"


def rel(from_url: str, to_url: str) -> str:
    """A relative link from one built page to another, or to a site file."""
    depth = from_url.count("/")
    prefix = "../" * depth
    return (prefix + to_url) or "./"


def load_config() -> dict:
    with open(ROOT / "site.toml", "rb") as fh:
        return tomllib.load(fh)


def natural(text: str) -> list:
    """Sort key that puts P2.10 after P2.9."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", text)]


def image_size(path: Path | bytes) -> tuple[int, int] | None:
    """Width and height of a PNG or a JPEG, read from its header."""
    data = path if isinstance(path, bytes) else path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def human_size(n: float) -> str:
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}"
        n /= 1024
    return ""


class _WithoutAnswers(HTMLParser):
    """The text of a page as the room may search it: without what is inside a
    folded answer. A fold that only shows what a file looks like stays in."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.stack: list[bool] = []     # for each open <details>: is it an answer?

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            cls = (dict(attrs).get("class") or "").split()
            self.stack.append("answer" in cls and "example" not in cls)

    def handle_endtag(self, tag):
        if tag == "details" and self.stack:
            self.stack.pop()
        self.out.append(" ")

    def handle_data(self, data):
        if not any(self.stack):
            self.out.append(data)


def searchable(fragment: str) -> str:
    p = _WithoutAnswers()
    p.feed(fragment)
    return re.sub(r"\s+", " ", "".join(p.out)).strip()


def plain(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


# -------------------------------------------------------------- markdown --

class LinkRewriter(Treeprocessor):
    """Point every link and every picture of a Markdown file at the built site.

    A link to another .md of docs/ becomes a link to its page. A picture or a
    file beside the Markdown is copied into the site, and a picture gets its
    size, so the page does not jump while it loads.
    """

    def __init__(self, md, builder):
        super().__init__(md)
        self.builder = builder

    def run(self, root):
        b = self.builder
        page, here = b.current, b.current_dir
        for el in root.iter():
            for attr in ("href", "src"):
                target = el.get(attr)
                if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith(("#", "//")):
                    continue
                path, _, anchor = target.partition("#")
                found = next((f for f in ((here / path), (here / unquote(path))) if f.exists()), None)
                where = f"{b.current_source}: {target}"
                if found is None:
                    b.errors.append(f"{where} is not there")
                    continue
                found = found.resolve()
                if found.suffix == ".md":
                    to = b.by_source.get(found)
                    if to is None:
                        b.errors.append(f"{where} is a page the site does not have")
                        continue
                    new = rel(page.url, to.url)
                else:
                    if not any(base in found.parents for base in (DOCS, SESSIONS)):
                        b.errors.append(f"{where} is outside docs/ and sessions/")
                        continue
                    site_path = found.relative_to(DOCS if DOCS in found.parents else ROOT).as_posix()
                    b.linked.append(found)
                    b.assets[site_path] = found
                    if found.suffix.lower() in (".html", ".htm"):
                        # a report made by a tool loads its script and pictures from beside it
                        for dep in beside(found):
                            b.assets[dep.relative_to(DOCS if DOCS in dep.parents else ROOT).as_posix()] = dep
                    new = quote(rel(page.url, site_path))
                    if el.tag == "img":
                        light = b.lighter(found)
                        if light:   # the page shows the lighter copy; a click opens the picture itself
                            light_path = light.relative_to(ROOT).as_posix()
                            b.assets[light_path] = light
                            el.set("data-full", new)
                            new = quote(rel(page.url, light_path))
                        size = image_size(found)
                        if size:
                            el.set("width", str(size[0]))
                            el.set("height", str(size[1]))
                        el.set("loading", "lazy")
                        el.set("decoding", "async")
                el.set(attr, new + (f"#{anchor}" if anchor else ""))


class LinkExtension(Extension):
    def __init__(self, builder, **kwargs):
        self.builder = builder
        super().__init__(**kwargs)

    def extendMarkdown(self, md):
        md.treeprocessors.register(LinkRewriter(md, self.builder), "ob_links", 1)


def make_markdown(builder) -> markdown.Markdown:
    return markdown.Markdown(
        extensions=[
            "abbr", "admonition", "attr_list", "def_list", "footnotes",
            "md_in_html", "tables", "toc", "sane_lists",
            "pymdownx.details", "pymdownx.highlight", "pymdownx.inlinehilite",
            "pymdownx.superfences", "pymdownx.tabbed", "pymdownx.keys",
            "pymdownx.mark", "pymdownx.tasklist", "pymdownx.tilde",
            LinkExtension(builder),
        ],
        extension_configs={
            # headings get the anchors GitHub gives them, so a link written for
            # GitHub lands on the same heading here
            "toc": {"permalink": "#", "permalink_title": "Link to this section",
                    "toc_depth": "2-3", "slugify": slugs.slugify(case="lower")},
            "pymdownx.highlight": {"use_pygments": True, "css_class": "highlight",
                                   "guess_lang": False, "pygments_lang_class": True},
            "pymdownx.tabbed": {"alternate_style": True},
            "pymdownx.tasklist": {"custom_checkbox": False},
        },
        output_format="html",
    )


# ------------------------------------------------------------------ build --

OWNER = re.compile(r'<span class="ob-owner(?P<cls>[^"]*)">(?P<who>[^<]+)</span>')
# how a strain that is not from a person is drawn, and said: one, several
HOSTS = {"Homo sapiens": "person", "Bos taurus": "cow", "Ovis aries": "sheep", "Apis mellifera": "bee"}
OTHERS = {"cow": ("1 cow", "{n} cattle"), "sheep": ("1 sheep", "{n} sheep"),
          "bee": ("1 honey bee", "{n} honey bees"), "bowl": ("1 from pet food", "{n} from pet food"),
          "river": ("1 from river water", "{n} from river water"),
          "unknown": ("1 with no record", "{n} with no record")}
BARE_IMG = re.compile(r'(<a\b[^>]*>\s*)?(<img\b[^>]*\bsrc="([^"]+)"[^>]*>)')
FULL = re.compile(r'\bdata-full="([^"]+)"')     # a picture shown as a lighter copy: where the picture itself is


class Builder:
    def __init__(self, cfg: dict, today: str = "", open_all: bool = False):
        self.cfg = cfg
        self.out = OUT
        # the date in Valencia, which decides the sessions that are open
        self.today = today or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(
            hours=int(cfg["site"]["utc_offset"][:3]))).date().isoformat()
        self.open_all = open_all
        self.trainers = {t["initials"]: t for t in cfg["trainer"]}
        self.stops = {s["n"]: s for s in cfg["stop"]}
        self.days = [s for s in cfg["section"] if s.get("day")]
        self.errors: list[str] = []
        self.notes: list[str] = []      # things to tell whoever builds, that do not stop the build
        self.hold: list[str] = cfg.get("drive", {}).get("hold", [])   # what stays out of sessions/
        self.inputs_seen: set = set()   # (session, name) of every input of site.toml that has its box
        self.assets: dict[str, Path] = {}       # site path -> the file to copy there
        self.generated: dict[str, bytes] = {}   # site path -> a file made here, such as a zip
        self.downloads: set[str] = set()        # the site paths offered as files to keep
        self._light: dict | None = None         # light/pictures.json, read once
        self.linked: list[Path] = []            # what the Markdown being read shows or links to
        self.by_source: dict[Path, Page] = {}   # a Markdown file -> the page built from it
        self.current: Page | None = None
        self.current_dir: Path = DOCS
        self.current_source = ""
        self.md = make_markdown(self)
        self._guide_html = None
        self._prints: dict[str, str] = {}
        self.pages = self.collect_pages()

    # -- the list of pages ---------------------------------------------------

    def collect_pages(self) -> list[Page]:
        cfg = self.cfg
        pages = [Page(file="index.md", nav="Home", section={"title": "Home", "short": "Home"}, kind="home")]
        ids = [s["id"] for s in cfg["session"]]
        if len(set(ids)) != len(ids):
            sys.exit("site.toml: two sessions with the same id")
        for section in cfg["section"]:
            for entry in section["pages"]:
                pages.append(Page(file=entry["file"], nav=entry["nav"], section=section,
                                  icon=entry.get("icon", ""), home=entry.get("home", "")))
            if not section.get("day"):
                continue
            todays = sorted((s for s in cfg["session"] if s["day"] == section["day"]),
                            key=lambda s: s["start"])
            for s in todays:
                m = re.fullmatch(r"([TP])([1-8])", s["id"])
                if not m:
                    sys.exit(f"site.toml: session id {s['id']!r} is not T1 to T8 or P1 to P8")
                kind, n = KIND[m.group(1)], int(m.group(2))
                if n not in self.stops:
                    sys.exit(f"site.toml: no [[stop]] with n = {n} for session {s['id']}")
                for who in s["trainers"]:
                    if who not in self.trainers:
                        sys.exit(f"site.toml: session {s['id']}: {who} is not a trainer")
                for item in s.get("inputs", []):
                    if not INPUT_NAME.fullmatch(item.get("name", "")) or not item.get("label"):
                        sys.exit(f"site.toml: session {s['id']}: an input needs a name of letters, "
                                 f"digits, '.', '-' and '_', and a label: {item!r}")
                off = cfg["site"]["utc_offset"]
                pages.append(Page(
                    file="", nav=s["title"], section=section, kind=kind,
                    url=f"day-{section['day']}/{kind}-{n}/",
                    title=f"{kind.title()} {n}: {s['title']}",
                    number=str(n), name=s["title"], owners=list(s["trainers"]),
                    start=f"{section['date']}T{s['start']}:00{off}", end=f"{section['date']}T{s['end']}:00{off}",
                    session=s, stop=self.stops[n], folder_token=s.get("folder", "")))
        listed = {p.file for p in pages if p.file}
        on_disk = {p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*.md")}
        on_disk -= set(cfg.get("archive", {}).get("pages", []))   # kept, and not built
        missing, unlisted = sorted(listed - on_disk), sorted(on_disk - listed)
        if missing:
            sys.exit("site.toml lists pages that do not exist:\n  " + "\n  ".join(missing))
        if unlisted:
            sys.exit("pages under docs/ that site.toml does not list:\n  " + "\n  ".join(unlisted))
        for p in pages:
            if p.file:
                p.url = url_of(p.file)
                self.by_source[(DOCS / p.file).resolve()] = p
        return pages

    def part_url(self, page: Page, k: int) -> str:
        return f"{page.url}part-{k}/"

    # -- Markdown, from docs/ or from a session folder -------------------------

    def render_markdown(self, page: Page, source: Path, authored: bool = False) -> tuple[str, str]:
        """A Markdown file as (its first title, its HTML). The table of contents
        it gives is left in self.md.toc_tokens."""
        text = source.read_text(encoding="utf-8")
        shown = source.relative_to(ROOT).as_posix()
        if authored:
            bad = UNSAFE.search(text)
            if bad:
                self.errors.append(f"{shown}: has {bad.group(0).strip()!r}, which a page of the site cannot carry")
                return "", ""
            # the site lists the headings beside the page, so a list written by hand goes
            out, skipping = [], False
            for line in text.splitlines():
                if CONTENTS_HEADING.match(line.strip()):
                    skipping = True
                    continue
                if skipping and (not line.strip() or LIST_LINE.match(line)):
                    continue
                skipping = False
                out.append(line)
            text = "\n".join(out)
        self.current, self.current_dir, self.current_source = page, source.parent, shown
        self.md.reset()
        body = self.md.convert(text)
        title = ""
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>\s*", body, re.S)
        if h1:
            title = re.sub(r'<a class="headerlink".*?</a>', "", h1.group(1)).strip()
            body = body[: h1.start()] + body[h1.end():]
        body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
        if authored:
            # A file exported from a document editor can cut one piece of code into
            # several, and leaves a doubled backtick at every cut. It is not text.
            body = re.sub(r"<code>([^<]*)</code>", lambda m: "<code>" + m.group(1).replace("``", "") + "</code>", body)
        # a picture on its own opens larger on a click
        body = BARE_IMG.sub(lambda m: m.group(0) if m.group(1) else
                            f'<a class="shot__open" href="{FULL.search(m.group(2)).group(1) if FULL.search(m.group(2)) else m.group(3)}">'
                            f'{m.group(2)}</a>', body)
        return title, body

    def toc_of_markdown(self) -> list:
        toc = self.md.toc_tokens
        if toc and toc[0]["level"] == 1:
            toc = toc[0]["children"] + toc[1:]
        return toc

    @staticmethod
    def search_of(title: str, body: str) -> list:
        """One entry for the page and one for each h2 section, so a hit lands
        on the part of the page that matched."""
        parts = re.split(r'(<h2 id="[^"]+">.*?</h2>)', body, flags=re.S)
        out = [("", title, plain(parts[0])[:600])]
        for i in range(1, len(parts), 2):
            hid = re.search(r'id="([^"]+)"', parts[i]).group(1)
            head = plain(re.sub(r'<a class="headerlink".*?</a>', "", parts[i]))
            out.append((hid, head, plain(parts[i + 1] if i + 1 < len(parts) else "")[:900]))
        return out

    def convert_doc(self, page: Page) -> None:
        title, body = self.render_markdown(page, DOCS / page.file)
        page.title = plain(title) or page.nav
        page.toc = self.toc_of_markdown()
        if page.file.endswith("/index.md") and page.section.get("day"):
            page.kind = "day"
        page.name = page.title
        body = OWNER.sub(self.owner_badge, body)
        # Initials in bold in a timetable are a trainer too.
        body = re.sub(r"<strong>([A-Z]{2})</strong>",
                      lambda m: self.owner_badge(m.group(1)) if m.group(1) in self.trainers
                      else m.group(0), body)
        body = body.replace('<div class="ob-trainers"></div>', self.trainer_cards())
        body = body.replace('<div class="ob-daybar"></div>', self.daybar())
        body = body.replace('<div class="ob-start"></div>', self.start_cards(page))
        body = re.sub(r'<div class="ob-problem" data-organism="([a-z]+)"></div>',
                      lambda s: self.problem(page, s.group(1)), body)
        shown: list = []
        body = re.sub(r'<div class="ob-deck" data-deck="([A-Za-z0-9._/-]+)"></div>',
                      lambda s: self.extra_deck(page, s.group(1), shown), body)
        body = re.sub(r'<div class="ob-strains" data-organism="([a-z]+)"></div>',
                      lambda s: self.strains(page, s.group(1)), body)
        page.search = [*self.search_of(page.title, body), *shown]
        page.body = body

    # -- a session: whatever is in its folder -----------------------------------

    def session_files(self, s: dict) -> tuple[list[Path], list[Path]]:
        """The Markdown files of a session, in reading order, and its decks."""
        folder = SESSIONS / s["id"]
        if not folder.is_dir():
            return [], []
        files = [f for f in folder.rglob("*") if f.is_file() and not f.name.startswith(".")]
        for f in files:
            name = f"{s['id']}/{f.relative_to(folder).as_posix()}"
            stop = (f"sessions/{name} is held back by hold in site.toml ([drive]): "
                    "take it out of sessions/, or its line out of hold")
            if any(fnmatch.fnmatchcase(name, p) for p in self.hold) and stop not in self.errors:
                self.errors.append(stop)
        # a README.md at the top of the folder is a note for the trainers, not a page
        mds = sorted((f for f in files if f.suffix.lower() == ".md"
                      and not (f.parent == folder and f.name.lower() == "readme.md")),
                     key=lambda f: natural(f.relative_to(folder).as_posix()))
        if s.get("parts"):
            wanted = [folder / p for p in s["parts"]]
            for w in wanted:
                if not w.is_file():
                    self.errors.append(f"site.toml: session {s['id']}: parts names "
                                       f"{w.relative_to(folder)}, which is not there")
            mds = [w for w in wanted if w.is_file()] + [f for f in mds if f not in wanted]
        # a guide comes first, then the slides and the notes; a PDF after a file of its own kind
        decks = sorted((f for f in files if f.suffix.lower() in DECKS or f.suffix.lower() in PAGES),
                       key=lambda f: ("guide" not in f.stem.lower(), f.suffix.lower() == ".pdf",
                                      natural(f.name)))
        return mds, decks

    def is_open(self, s: dict) -> bool:
        return self.open_all or not s.get("opens") or self.today >= s["opens"]

    def convert_session(self, page: Page) -> list[Page]:
        """Fill in a session page. Returns the pages of its later parts, if any."""
        s = page.session
        guided = bool(s.get("guide") and (GUIDES / s["guide"] / "guide.md").is_file())
        # a day to open on keeps back what a session has; one with nothing has nothing to keep back
        page.open = self.is_open(s) or not (guided or any(self.session_files(s)))
        if not page.open:
            page.body = self.waiting(page)
            return []
        if guided:
            body = self.guide_body(page)
            own = (f'<h2 class="part-title" id="part">{page.part_title}</h2>' if page.part_title else "")
            page.body = own + self.guide_material(page) + body
            page.state = "Guide"
            return []
        folder = SESSIONS / s["id"]
        mds, decks = self.session_files(s)
        extra: list[Page] = []
        made_page = [d for d in decks if d.suffix.lower() in PAGES and "guide" in d.stem.lower()
                     and "answer" not in d.stem.lower()]
        if page.kind == "practical" and len(made_page) == 1 and not mds:
            # a guide made as one web page: its text is the page, its PDFs and slides follow it
            page.body = self.html_guide_body(page, made_page[0])
            block, views = self.material(page, [], decks, [], apart=True)
            for view in views:
                m = re.search(r'<h2 id="([^"]+)">(.*?)</h2>', view)
                page.rail.append({"id": m.group(1), "kind": "plain", "number": None,
                                  "title": m.group(2), "min": "", "steps": []})
            own = (f'<h2 class="part-title" id="part">{page.part_title}</h2>' if page.part_title else "")
            page.body = (own + block + self.folder_box(page) + self.inputs_box(page) + page.body
                         + "".join(views))
            page.state = "Guide"
            return []
        if decks:
            page.state = ("Guide" if page.kind == "practical" and any("guide" in d.stem.lower() for d in decks)
                          else "Notes" if all("note" in d.stem.lower() for d in decks) else "Slides")
        if mds:
            page.state = "Guide" if page.kind == "practical" else page.state or "Notes"
            # one page per Markdown file: the first is the page of the session
            for k in range(2, len(mds) + 1):
                extra.append(Page(
                    file="", nav=page.nav, section=page.section, kind=page.kind,
                    url=self.part_url(page, k), number=page.number, name=page.name,
                    owners=page.owners, start=page.start, end=page.end, session=s, stop=page.stop,
                    part=k, folder_token=page.folder_token, state=page.state))
            everyone = [page] + extra
            base_title = page.title
            for p, source in zip(everyone, mds):
                p.parts = everyone if extra else []
                self.by_source[source.resolve()] = p
            self.linked, bodies = [], []
            for p, source in zip(everyone, mds):
                title, body = self.render_markdown(p, source, authored=True)
                p.part_title = title or html.escape(source.stem)
                p.part_name = self.original_name(source, folder)
                p.authored = source.relative_to(ROOT).as_posix()
                p.toc = self.toc_of_markdown()
                p.title = base_title + (f", part {p.part or 1}" if extra else "")
                p.search = self.search_of(plain(p.part_title), body)
                if p.kind == "practical":
                    body, p.steps = self.mark_steps(body)
                bodies.append(body)
            linked = sorted(set(self.linked))
            for p, body in zip(everyone, bodies):
                p.material, p.body = self.material(p, mds, decks, linked), body
        elif decks:
            page.search = [("", page.title, "")]
            page.body = self.material(page, [], decks, [])
        else:
            page.body = self.waiting(page)
        return extra

    @staticmethod
    def mark_steps(body: str) -> tuple[str, list]:
        """The steps of a practical written by a trainer: each part of it, under
        an h2 or an h3, with commands to run. As in the guides of P5, P6 and P8,
        the reader can tick each one as done, and the side list counts them."""
        heads = list(MD_HEADING.finditer(body))
        out, at, steps = [], 0, []
        for k, m in enumerate(heads):
            end = heads[k + 1].start() if k + 1 < len(heads) else len(body)
            if not COMMANDS.search(body, m.end(), end):
                continue
            level, hid, inner = m.groups()
            name = plain(re.sub(r'<a class="headerlink".*?</a>', "", inner))
            out.append(body[at:m.start()])
            out.append(f'<h{level} id="{hid}" class="step-md" data-step="{html.escape(name)}">'
                       f'<span class="step-md__t">{inner}</span></h{level}>')
            at = m.end()
            steps.append(hid)
        out.append(body[at:])
        return "".join(out), steps

    @staticmethod
    def original_name(source: Path, folder: Path) -> str:
        """The name a trainer gave a part: the name of its file, or of its folder
        when the file is a README. A file named after its tool, such as
        mlst_README.md, is that tool: mlst."""
        if source.name.lower() == "readme.md" and source.parent != folder:
            return source.parent.name
        return re.sub(r"(?i)[_ -]+readme$", "", source.stem) or source.stem

    def finish_parts(self, page: Page) -> None:
        """The top of a page written by a trainer: the switch between the parts
        of a practical in several, each under the name of its file; the title its
        author gave it; its original files; and the box for the reader's folder."""
        if not page.authored:
            return
        nav = ""
        if page.parts:
            tabs = "".join(
                f'<a href="{rel(page.url, p.url)}"' + (' aria-current="page"' if p is page else "") + ">"
                f'<span class="parts__n">{k}</span><span>{html.escape(p.part_name)}</span></a>'
                for k, p in enumerate(page.parts, 1))
            nav = f'<nav class="parts" aria-label="The parts of this practical">{tabs}</nav>'
        page.body = (nav + f'<h2 class="part-title" id="part">{page.part_title}</h2>'
                     + page.material + self.folder_box(page) + self.inputs_box(page) + page.body)

    def lighter(self, picture: Path) -> Path | None:
        """The lighter copy pictures.py made of a heavy picture, if it is still
        the copy of this very file."""
        if self._light is None:
            index = LIGHT / "pictures.json"
            self._light = json.loads(index.read_text(encoding="utf-8")) if index.is_file() else {}
        was = self._light.get(picture.relative_to(ROOT).as_posix()) if ROOT in picture.parents else None
        if not was or not was.get("light"):
            return None
        copy = ROOT / was["light"]
        if not copy.is_file() or hashlib.md5(picture.read_bytes()).hexdigest() != was["md5"]:
            self.notes.append(f"{picture.relative_to(ROOT).as_posix()} has changed since its lighter copy "
                              "was made. Run python3 pictures.py")
            return None
        return copy

    # -- the original files of a session, to keep ---------------------------------

    def original(self, page: Page, site_path: str, label: str, name: str,
                 source: Path | None = None, data: bytes | None = None,
                 entries: list[tuple[str, Path]] | None = None, opens: bool = False) -> str:
        """One file as its author made it, offered to download under its own name.
        With entries it is a zip of those files, built here. With opens it is a
        page to read in the browser, opened in a tab of its own."""
        if source is not None:
            self.assets[site_path] = source
            size = source.stat().st_size
        else:
            data = data if data is not None else self.packed(entries)
            self.generated[site_path] = data
            size = len(data)
        self.downloads.add(site_path)
        kind = FILE_KINDS.get(Path(name).suffix.lower(), Path(name).suffix.lstrip(".").upper())
        url = quote(rel(page.url, site_path))
        how = (f'href="{url}" target="_blank" rel="noopener"' if opens
               else f'href="{url}" download="{html.escape(name)}"')
        return (f'<a class="dl" {how}>{art.icon("external" if opens else "download")}'
                f'<span><b>{label}</b><small>{html.escape(name)} &middot; {kind}, {human_size(size)}</small></span></a>')

    @staticmethod
    def packed(entries: list[tuple[str, Path]]) -> bytes:
        """A zip of some files, the same bytes every time it is built."""
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for name, src in sorted(entries):
                info = zipfile.ZipInfo(name, date_time=(2026, 12, 14, 9, 30, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, src.read_bytes())
        return buf.getvalue()

    def drawn(self, f: Path) -> tuple[Path, dict] | None:
        """The pictures slides.py drew of a deck, if it has drawn them."""
        d = SLIDES / f.parent.name / re.sub(r"[^A-Za-z0-9._-]+", "-", f.stem).strip("-")
        shown = f.relative_to(ROOT).as_posix()
        if not (d / "deck.json").is_file():
            self.notes.append(f"{shown}: not drawn yet, so its page only offers the file. Run python3 slides.py")
            return None
        info = json.loads((d / "deck.json").read_text(encoding="utf-8"))
        if info.get("md5") != hashlib.md5(f.read_bytes()).hexdigest():
            self.notes.append(f"{shown}: has changed since its slides were drawn. Run python3 slides.py")
        return d, info

    def extra_deck(self, page: Page, key: str, found: list) -> str:
        """A deck that is not the material of a session, in a page of docs/: the
        pictures slides.py --extra drew of it. Its file is in the repository only
        when slides.py --offer kept it there, and then the page offers it, with
        its PDF, to download; otherwise it offers nothing."""
        d = SLIDES / key
        if not (d / "deck.json").is_file():
            self.errors.append(f"{page.file}: slides/{key}/ is not drawn. Run python3 slides.py --extra")
            return ""
        info = json.loads((d / "deck.json").read_text(encoding="utf-8"))
        files = ""
        if info.get("file"):
            mine = []
            for name in (info["file"], info.get("pdf")):
                if not name:
                    continue
                f = d / name
                if not f.is_file():
                    self.errors.append(f"slides/{key}/{name} is missing. Run python3 slides.py --extra ... --offer")
                    continue
                kind = DECKS.get(f.suffix.lower(), f.suffix.lstrip(".").upper())
                mine.append(self.original(page, f"{d.relative_to(ROOT).as_posix()}/{name}",
                                          f"{kind}, {human_size(f.stat().st_size)}", name, source=f))
            files = f'<div class="dls">{"".join(mine)}</div>'
        view, words = self.deck(page, Path(info["source"]), "Slides", "slides", d, info, files)
        found += words
        return view

    def deck(self, page: Page, f: Path, what: str, anchor: str, d: Path, info: dict,
             files: str = "") -> tuple[str, list]:
        """A deck inside the page, and what the search should know of it. Slides
        are shown one at a time, over a strip of small ones; notes, as pages to
        scroll. With scripts off the slides are a sheet of small ones, each a link
        to the slide, and the notes are the same pages."""
        base, n = d.relative_to(ROOT).as_posix(), info["n"]
        w, h = info["width"], info["height"]
        for k in range(1, n + 1):
            self.assets[f"{base}/{k:03d}.webp"] = d / f"{k:03d}.webp"

        def src(k: int) -> str:
            return quote(rel(page.url, f"{base}/{k:03d}.webp"))

        name = html.escape(f.name)
        found = []

        def head(count: str) -> str:   # the name of the deck, and its files to download beside it
            return (f'<div class="deck__head"><div><h2 id="{anchor}">{what}</h2>'
                    f'<p class="deck__name">{name} &middot; {count}</p></div>{files}</div>')

        if info["kind"] == "slides":
            self.assets[f"{base}/thumbs.webp"] = d / "thumbs.webp"
            cols, rows = info["columns"], info["rows"]
            items = []
            for k in range(1, n + 1):
                title = html.escape(info["titles"][k - 1])
                x = ((k - 1) % cols) / (cols - 1) * 100
                y = ((k - 1) // cols) / (rows - 1) * 100 if rows > 1 else 0
                items.append(f'<li><a id="{anchor}-n{k}" href="{src(k)}" data-t="{title}" '
                             f'aria-label="Slide {k}: {title}"><i style="background-position:{x:.2f}% {y:.2f}%"></i>'
                             f'<b>{k}</b></a></li>')
                found.append((f"{anchor}-n{k}", f"Slide {k}: {html.unescape(title)}", info["text"][k - 1][:260]))
            thumbs = quote(rel(page.url, f"{base}/thumbs.webp"))
            count = f"{n} of its {info['of']} slides" if info.get("left_out") else f"{n} slides"
            view = (f'<section class="deck deck--slides" data-deck="{anchor}" data-n="{n}" style="--ar:{w}/{h}">'
                    f'<style>[data-deck="{anchor}"] .deck__list i{{background-image:url("{thumbs}");'
                    f'background-size:{cols * 100}% {rows * 100}%}}</style>'
                    f'{head(count)}<ol class="deck__list">{"".join(items)}</ol></section>')
        else:
            pages = "".join(
                f'<img id="{anchor}-n{k}" src="{src(k)}" width="{w}" height="{h}" '
                f'loading="{"eager" if k == 1 else "lazy"}" decoding="async" alt="Page {k} of {n}">'
                for k in range(1, n + 1))
            found = [(f"{anchor}-n{k}", f"{what}, page {k}", info["text"][k - 1][:420]) for k in range(1, n + 1)]
            view = (f'<section class="deck deck--pages" data-deck="{anchor}" data-n="{n}">'
                    f'{head(f"{n} pages")}<div class="deck__scroll" tabindex="0" role="group" aria-label="{what}, {n} pages">{pages}</div>'
                    f'</section>')
        return view, found

    def material(self, page: Page, mds: list[Path], decks: list[Path], linked: list[Path],
                 apart: bool = False) -> str | tuple[str, list[str]]:
        """What the trainers put in the folder of a session, as they made it:
        the slides and the notes, each Markdown file, and one zip with the
        Markdown and the pictures it shows. The slides and the notes are also
        shown in the page, from the pictures slides.py drew of them. With apart,
        the list of files and the views come back apart, for a page whose guide
        is its own text: there the guide in PDF is the guide as printed."""
        code = page.session["id"]
        folder = SESSIONS / code
        items, views, used = [], [], {}
        # a PDF with the name of a PowerPoint file beside it is that file, exported: offered with it
        made = {d.stem for d in decks if d.suffix.lower() in DECKS and d.suffix.lower() != ".pdf"}
        exported = {d.stem: d for d in decks if d.suffix.lower() == ".pdf" and d.stem in made}
        for f in decks:
            if f.suffix.lower() in PAGES:
                items.append(self.original(page, f.relative_to(ROOT).as_posix(),
                                           "Guide, as one page" if "guide" in f.stem.lower() else "Page",
                                           f.name, source=f, opens=True))
                continue
            if f in exported.values():
                continue
            what = ("Notes" if "note" in f.stem.lower() else
                    "Guide with the answers" if "guide" in f.stem.lower() and "answer" in f.stem.lower() else
                    ("Guide, as printed" if apart else "Guide") if "guide" in f.stem.lower() else "Slides")
            kind = DECKS[f.suffix.lower()]
            shown = f.suffix.lower() == ".pdf"   # a browser shows a PDF in the page, not a PowerPoint file
            got = self.drawn(f) if page.part == 0 else None
            beside = exported.get(f.stem)

            def offer(label: str) -> list[str]:
                out = [self.original(page, f.relative_to(ROOT).as_posix(), label, f.name, source=f)]
                if beside:
                    out.append(self.original(page, beside.relative_to(ROOT).as_posix(),
                                             f"PDF, {human_size(beside.stat().st_size)}", beside.name,
                                             source=beside))
                return out

            if not got:
                items += offer(what)
                if shown and not views and page.part == 0:
                    url = quote(rel(page.url, f.relative_to(ROOT).as_posix()))
                    views.append(f'<div class="slides__view"><iframe src="{url}#view=FitH" loading="lazy" '
                                 f'title="{what} of {html.escape(page.name)}"></iframe></div>')
                continue
            d, info = got
            mine = offer(f"{kind}, {human_size(f.stat().st_size)}")
            if info.get("pdf") and not beside:
                made = d / info["pdf"]
                mine.append(self.original(page, f"{d.relative_to(ROOT).as_posix()}/{info['pdf']}",
                                          f"PDF, {human_size(made.stat().st_size)}", info["pdf"], source=made))
            files = f'<div class="dls">{"".join(mine)}</div>'
            used[what] = used.get(what, 0) + 1
            anchor = (re.sub(r"[^a-z]+", "-", what.lower())
                      + ("" if used[what] == 1 else "-" + "abcdefgh"[used[what] - 1]))
            view, found = self.deck(page, f, what, anchor, d, info, files)
            views.append(view)
            page.search = [*(page.search or [("", page.title, "")]), *found]
        for k, f in enumerate(mds, 1):
            label = (f"Part {k}" if len(mds) > 1 else "Guide" if page.kind == "practical" else "Notes")
            items.append(self.original(page, f.relative_to(ROOT).as_posix(), label,
                                       f.relative_to(folder).as_posix().replace("/", "_"), source=f))
        # a data file a trainer left in the folder, which nothing else offers: its own download
        for f in sorted(p for p in folder.rglob("*") if p.is_file() and not p.name.startswith(".")):
            if (f.suffix.lower() in DECKS or f.suffix.lower() in PAGES or f.suffix.lower() == ".md"
                    or f.relative_to(ROOT).as_posix() in self.assets):
                continue
            items.append(self.original(page, f.relative_to(ROOT).as_posix(), "File",
                                       f.relative_to(folder).as_posix().replace("/", "_"), source=f))
        if mds and (linked or len(mds) > 1):
            inside = [f for f in linked if folder in f.parents]
            entries = [(f"{code}/{f.relative_to(folder).as_posix()}", f) for f in [*mds, *inside]]
            what = "Everything" if inside else "Every part"
            items.append(self.original(page, f"sessions/{code}/ONE-BAG_2026_{code}.zip",
                                       f"{what}, in one file", f"ONE-BAG_2026_{code}.zip",
                                       entries=entries))
        files = f'<div class="dls">{"".join(items)}</div>' if items else ""
        block = f'<div class="material"><p class="material__t">Original files</p>{files}</div>' if files else ""
        return (block, views) if apart else block + "".join(views)

    def guide_material(self, page: Page) -> str:
        """The guide of practicals 5, 6 and 8 as it was made: the page its own
        converter writes, and its Markdown."""
        code, short = page.session["id"], page.session["guide"]
        items = []
        one_page = GUIDES / short / "guide.html"
        if one_page.is_file():
            items.append(self.original(page, f"guides/{short}/{code}_guide.html", "Guide, as one page",
                                       f"{code}_guide.html", source=one_page))
        items.append(self.original(page, f"guides/{short}/{code}_guide.md", "Guide, in Markdown",
                                   f"{code}_guide.md", source=GUIDES / short / "guide.md"))
        return (f'<div class="material"><p class="material__t">Original files</p>'
                f'<div class="dls">{"".join(items)}</div></div>')

    def folder_box(self, page: Page) -> str:
        """The box where a reader types the name of their folder, on a page whose
        commands carry the word the session uses for it."""
        token = page.folder_token
        if not token or not re.search(r"<code[^>]*>(?:(?!</code>).)*?" + re.escape(token), page.body, re.S):
            return ""
        return ('<div class="me"><label for="folder-name">Your folder</label>'
                f'<input id="folder-name" type="text" placeholder="{html.escape(token)}" maxlength="40" '
                'autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" '
                'aria-describedby="folder-note">'
                '<p class="me-note" id="folder-note" aria-live="polite">'
                f'The commands on this page say <code>{html.escape(token)}</code> where your own folder goes.</p></div>')

    def inputs_box(self, page: Page) -> str:
        """The boxes where a reader types the name of the file they work with, one
        for each example name of site.toml ("inputs") that the commands of the page
        use. Each box starts with the example; the commands follow what is typed."""
        wanted = page.session.get("inputs", []) if page.session else []
        if not wanted:
            return ""
        commands = " ".join(plain(m.group(0)) for m in COMMANDS.finditer(page.body))
        rows = []
        for item in wanted:
            name = item["name"]
            if name not in commands:
                continue
            self.inputs_seen.add((page.session["id"], name))
            k = len(rows) + 1
            label = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(item["label"]))
            rows.append(f'<label for="input-{k}">{label}</label><div class="me__row">'
                        f'<input id="input-{k}" type="text" value="{html.escape(name)}" '
                        f'placeholder="{html.escape(name)}" maxlength="80" '
                        f'data-token="{html.escape(name)}" data-key="{html.escape(page.session["id"])}:{html.escape(name)}" '
                        'autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" '
                        'aria-describedby="input-note">'
                        f'<button class="me__reset" type="button" data-for="input-{k}" disabled '
                        f'aria-label="Default: go back to {html.escape(name)}">Default</button></div>')
        if not rows:
            return ""
        what = "file" if len(rows) == 1 else "files"
        return (f'<div class="me me--files"><p class="me__t">Your {what}</p>'
                '<p class="me-note" id="input-note" aria-live="polite">The commands use the trainers\' example. '
                'Type the name from your row and every command on this page uses it. '
                '<strong>Default</strong> puts the example back.</p>'
                f'<div class="me__fields">{"".join(rows)}</div></div>')

    def waiting(self, page: Page) -> str:
        """A session with nothing to show yet."""
        s = page.session
        names = " and ".join(self.trainers[o]["name"] for o in page.owners)
        if not page.open:
            day = self.long_date(s["opens"])[:-5]
            what = "guide" if page.kind == "practical" else "material"
            head = f"The {what} opens on {day}"
            text = (f"The {what} of this session is ready. It opens on the day of the session, because it "
                    "names what the sessions before it ask you to find out.")
        elif page.kind == "theory":
            head = "The slides go up before the session"
            text = f"{html.escape(names)} are preparing this talk. Its slides will be on this page before it starts."
        else:
            head = "The guide goes up before the session"
            text = (f"{html.escape(names)} are preparing this practical. Its guide will be on this page "
                    "before it starts.")
        out = f'<div class="soon">{art.bag("busy")}<div><h2 id="soon">{head}</h2><p>{text}</p></div></div>'
        # what a closed session does is told in its place; one with nothing yet says nothing of it
        about = "" if page.open else s.get("about", "")
        if about:
            about = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(about))
            out += f'<h2 id="about">What this session does</h2><p class="covers">{about}</p>'
        page.search = [("", page.title, plain(about))]
        return out

    # -- a practical that has its guide in guides/ -------------------------------

    @property
    def G(self):
        """The converter of the guides, as it is in the practicals folder."""
        if self._guide_html is None:
            sys.path.insert(0, str(GUIDES))
            import guide_html
            guide_html.PRACTICALS_DIR = GUIDES
            self._guide_html = guide_html
        return self._guide_html

    def guide_image(self, page: Page, short: str, caption: str, src: str) -> str:
        G = self.G
        site_path = posixpath.normpath(f"guides/{short}/{src}")
        path = ROOT / site_path
        if not path.is_file():
            sys.exit(f"guides/{short}/guide.md: picture {src} not found (run sync_guides.py)")
        size = image_size(path)
        dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
        self.assets[site_path] = path
        url = rel(page.url, site_path)
        alt = html.escape(re.sub(r"[*`]", "", caption), quote=True)
        cap = f"<figcaption>{G.inline(caption)}</figcaption>" if caption else ""
        return (f'<figure class="shot"><a class="shot__open" href="{url}">'
                f'<img src="{url}" alt="{alt}"{dims} loading="lazy" decoding="async">'
                f'</a>{cap}</figure>')

    def guide_body(self, page: Page) -> str:
        G = self.G
        s = page.session
        short = s["guide"]
        md_path = GUIDES / short / "guide.md"
        G.CURRENT_FOLDER = short
        G.load_outputs(short)
        G.render_image = lambda caption, src: self.guide_image(page, short, caption, src)
        blocks = G.parse_blocks(md_path.read_text(encoding="utf-8").splitlines())

        # The guide says its own title and time. They have to be the ones of
        # site.toml, or the site would say two things about one session.
        m = re.match(r"^Practical (\d+):\s*(.*)$", blocks[0][2]) if blocks[0][0] == "heading" else None
        if not m:
            sys.exit(f"guides/{short}/guide.md: must open with '# Practical N: title'")
        if int(m.group(1)) != page.stop["n"]:
            self.errors.append(f"session {s['id']}: guides/{short} is practical {m.group(1)}")
        if m.group(2) != page.name:   # the guide has its own name for the practical: it is shown too
            page.part_title = G.inline(blocks[0][2])
        rest = blocks[1:]
        if rest and rest[0][0] == "para":
            if f"{s['start']} to {s['end']}" not in rest[0][1]:
                self.errors.append(f"session {s['id']}: its guide says {rest[0][1]!r} "
                                   f"and site.toml {s['start']} to {s['end']}")
            rest = rest[1:]

        lead, sections = [], []
        for b in rest:
            if b[0] == "heading" and b[1] == 2:
                sections.append([b, []])
            elif sections:
                sections[-1][1].append(b)
            else:
                lead.append(b)

        page.folder_token = G.FOLDER_TOKEN
        # The box is in the page from the start, so nothing moves when the script fills it in.
        out = [G.folder_field().replace('<div class="me" hidden>', '<div class="me">', 1), G.render_blocks(lead)]
        page.rail, page.search = [], [("", page.title, searchable(out[1])[:600])]
        for heading, body in sections:
            number, text, minutes = G.split_heading(heading[2])
            is_ex = number is not None
            sid = f"exercise-{number}" if is_ex else G.slug(text)
            kind = ("exercise" if is_ex else "wrapup" if text.lower().startswith("wrap-up")
                    else "extra" if text.startswith("Extra") else "plain")
            mins = minutes.replace(" minutes", " min") if minutes else ""
            badge = f'<span class="ex-min">{mins}</span>' if mins else ""
            title = G.inline(text)
            if is_ex:
                h2 = (f'<h2 class="ex-head" id="{sid}-h"><span class="ex-n" aria-hidden="true">{number}</span>'
                      f'<span class="ex-t"><span class="ex-k">Exercise {number}</span> {title}</span>{badge}</h2>')
            else:
                h2 = f'<h2 class="sec-head" id="{sid}-h"><span class="ex-t">{title}</span>{badge}</h2>'
            inner = G.render_blocks(body, numbered=is_ex, prefix=f"{number}." if is_ex else "", anchors=is_ex)
            out.append(f'<section id="{sid}" class="gsec gsec--{kind}" aria-labelledby="{sid}-h">{h2}{inner}</section>')
            steps = [(n, G.species_em(html.escape(t, quote=False)) if t else "Step")
                     for n, t in (G.step_list(body, f"{number}.") if is_ex else [])]
            page.rail.append({"id": sid, "kind": kind, "number": number, "title": title,
                              "min": mins, "steps": steps})
            page.search.append((sid, (f"Exercise {number}. " if is_ex else "") + plain(title),
                                searchable(inner)[:1400]))
        return "".join(out)

    # -- a practical whose guide was made as one web page --------------------------

    def html_guide_body(self, page: Page, source: Path) -> str:
        """The guide of a practical as its own converter wrote it, one web page
        with its style and its script (P5_guide.html). Its text becomes the text
        of the page, like the guides written here: the sections with the look of
        the site, the exercises and their steps in the rail, the pictures as
        files of their own. Its header, its printed contents, its style and its
        script stay out; the page itself is still offered as it is."""
        s = page.session
        name = source.relative_to(ROOT).as_posix()
        text = source.read_text(encoding="utf-8")
        main = re.search(r"(?s)<main\b[^>]*>(.*)</main>", text)
        if not main:
            sys.exit(f"{name}: there is no <main> in it, so it is not a guide this site can read")
        h1 = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", text)
        if h1 and plain(h1.group(1)) != page.name:   # its own name for the practical is shown too
            page.part_title = h1.group(1).strip()
        when = re.search(r'(?s)<p class="when">(.*?)</p>', text)
        if when and f"{s['start']} to {s['end']}" not in when.group(1):
            self.errors.append(f"session {s['id']}: {name} says {plain(when.group(1))!r} "
                               f"and site.toml {s['start']} to {s['end']}")
        token = re.search(r'<input id="folder-name"[^>]*placeholder="([^"]+)"', text)
        page.folder_token = token.group(1) if token else ""
        body = re.sub(r'(?s)<nav class="contents".*?</nav>', "", main.group(1), count=1)

        # the pictures are inside the page as data: each becomes a file beside it
        kinds = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}

        def picture(m: re.Match) -> str:
            before, kind, data, after = m.group(1), m.group(2), m.group(3), m.group(4)
            if kind not in kinds:
                sys.exit(f"{name}: a picture of type {kind}, which this site does not take")
            raw = base64.b64decode(data)
            site_path = (f"sessions/{s['id']}/{source.stem}/"
                         f"{hashlib.sha1(raw).hexdigest()[:12]}.{kinds[kind]}")
            self.generated[site_path] = raw
            size = image_size(raw)
            dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
            url = quote(rel(page.url, site_path))
            attrs = re.sub(r'\s(?:loading|decoding|width|height)="[^"]*"', "", before + after)
            return f'<img src="{url}"{attrs}{dims} loading="lazy" decoding="async">'

        body = re.sub(r'<img\b([^>]*?)\ssrc="data:([^;"]+);base64,([^"]+)"([^>]*)>', picture, body)
        body = re.sub(r'(<figure class="shot">)\s*(<img src="([^"]+)"[^>]*>)',
                      r'\1<a class="shot__open" href="\3">\2</a>', body)

        sections = list(re.finditer(
            r'(?s)<section id="([^"]+)" class="([^"]+)"[^>]*>\s*<h2 class="section-title"[^>]*>(.*?)</h2>(.*?)</section>',
            body))
        if not sections or len(sections) != body.count("<section"):
            sys.exit(f"{name}: its sections are not the ones of the converter this site reads")
        lead = body[:sections[0].start()].strip()
        out = [lead]
        page.rail, page.search = [], [("", page.title, searchable(lead)[:600])]
        for m in sections:
            sid, was, head, inner = m.groups()
            number = re.search(r'<span class="ex-num">Exercise (\d+)', head)
            number = number.group(1) if number else None
            title = re.search(r'(?s)<span class="h-text">(.*?)</span>', head).group(1).strip()
            minutes = re.search(r'<span class="minutes">(.*?)</span>', head)
            is_ex = number is not None
            kind = ("exercise" if is_ex else "wrapup" if was == "wrapup"
                    else "extra" if plain(title).startswith("Extra") else "plain")
            mins = minutes.group(1).replace(" minutes", " min") if minutes else ""
            badge = f'<span class="ex-min">{mins}</span>' if mins else ""
            if is_ex:
                h2 = (f'<h2 class="ex-head" id="{sid}-h"><span class="ex-n" aria-hidden="true">{number}</span>'
                      f'<span class="ex-t"><span class="ex-k">Exercise {number}</span> {title}</span>{badge}</h2>')
            else:
                h2 = f'<h2 class="sec-head" id="{sid}-h"><span class="ex-t">{title}</span>{badge}</h2>'
            inner = re.sub(r"\s*<hr>\s*$", "", inner)
            out.append(f'<section id="{sid}" class="gsec gsec--{kind}" aria-labelledby="{sid}-h">{h2}{inner}</section>')
            steps = [(n, t.strip()) for n, t in re.findall(
                r'(?s)<h3 class="step-title" id="step-[^"]+"><span class="step-num">([\d.]+?)\.?</span>(.*?)</h3>',
                inner)]
            page.rail.append({"id": sid, "kind": kind, "number": number, "title": title,
                              "min": mins, "steps": steps})
            page.search.append((sid, (f"Exercise {number}. " if is_ex else "") + plain(title),
                                searchable(inner)[:1400]))
        return "".join(out)

    # -- the page "The data": the two problems and the strains --------------------

    def strain_rows(self, name: str) -> list[dict]:
        path = DATA / f"ONE-BAG_{name}_strains.tsv"
        if not path.is_file():
            sys.exit(f"data/{path.name} is not there. Run python3 strains.py on the shared folder.")
        with path.open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    @staticmethod
    def drawn_as(row: dict) -> str:
        """What a strain is drawn as in a problem: a person, an animal, or where it was found."""
        host, source = row.get("host", ""), row.get("isolation_source", "").lower()
        if host in HOSTS:
            return HOSTS[host]
        if not host and "pet food" in source:
            return "bowl"
        if not host and "water" in source:
            return "river"
        if not host and not source:
            return "unknown"
        sys.exit(f"The data: no drawing for {row.get('strain') or row.get('id')} (host {host or 'none'}, source {source or 'none'})")

    @staticmethod
    def counted(kinds: list[str]) -> str:
        """'2 cattle and 2 sheep': the animals and sources of a scene, in words."""
        said = [(OTHERS[k][1].format(n=kinds.count(k)) if kinds.count(k) > 1 else OTHERS[k][0])
                for k in dict.fromkeys(kinds)]
        return said[0] if len(said) == 1 else ", ".join(said[:-1]) + " and " + said[-1]

    def problem(self, page: Page, name: str) -> str:
        """The problem of one organism in three steps, counted from its table:
        where the samples come from, what reaches the lab, what to find out."""
        rows = self.strain_rows(name)
        if name == "tuberculosis":
            cases = [r for r in rows if r["set"].startswith("case")]
            people = [r for r in cases if self.drawn_as(r) == "person"]
            others = sorted((self.drawn_as(r) for r in cases if self.drawn_as(r) != "person"),
                            key=list(OTHERS).index)
            sources = (("Human health", f"<b>{len(people)}</b> human cases", "", art.scene_people(len(people))),
                       ("Animal health", f"<b>{len(others)}</b> animal cases", self.counted(others),
                        art.scene_others(others, barn=True)))
            lab = (art.scene_lab(plasmids=False), f"<b>{len(cases)}</b> genomes to investigate",
                   f"and <b>{len(rows) - len(cases)}</b> reference genomes of known lineage")
            asks = (("linked", "Are there ongoing outbreaks?"),
                    ("resistant", "Is antimicrobial resistance circulating?"))
            label, org = "The tuberculosis problem", "Tuberculosis"
        elif name == "efaecium":
            people = [r for r in rows if self.drawn_as(r) == "person"]
            others = sorted((self.drawn_as(r) for r in rows if self.drawn_as(r) != "person"),
                            key=list(OTHERS).index)
            sources = (("Human health", f"<b>{len(people)}</b> human isolates", "", art.scene_people(len(people))),
                       ("Animals, food and the environment", f"<b>{len(others)}</b> isolates",
                        self.counted(others), art.scene_others(others, barn=False)))
            lab = (art.scene_lab(plasmids=True), f"<b>{len(rows)}</b> complete genomes",
                   "each with a chromosome and its plasmids")
            asks = (("different", "What makes each strain different?"),
                    ("travels", "Do resistance genes travel between strains?"))
            label, org = "The Enterococcus faecium problem", "<i>Enterococcus faecium</i>"
        else:
            sys.exit(f"{page.file}: no problem is drawn for {name}")
        step = '<p class="problem__k"><b>{n}</b>{text}{tag}</p>'
        one = "".join(
            f'<div class="source"><p class="source__where">{where}</p>{scene}'
            f'<p class="source__n">{count}</p>' + (f'<p class="source__what">{what}</p>' if what else "") + "</div>"
            for where, count, what, scene in sources)
        two = f'{lab[0]}<p class="problem__big">{lab[1]}</p><p class="problem__and">{lab[2]}</p>'
        three = "".join(f'<div class="ask">{art.question(pic)}<p>{html.escape(text)}</p></div>' for pic, text in asks)
        return (f'<div class="problem problem--{name}" role="group" aria-label="{label}">'
                f'<p class="problem__org">{art.organism(name)}<span>{org}</span></p><div class="problem__steps">'
                f'<section class="problem__step problem__step--from">{step.format(n=1, text="Where the samples come from", tag="")}{one}</section>'
                f'<section class="problem__step problem__step--lab">'
                + step.format(n=2, text="What reaches the lab", tag='<span class="here">You are here</span>')
                + f'{two}</section>'
                f'<section class="problem__step problem__step--ask">{step.format(n=3, text="What you have to find out", tag="")}{three}</section>'
                "</div></div>")

    def strains(self, page: Page, name: str) -> str:
        """The table of the strains of one organism, with a filter and the files to keep."""
        rows = self.strain_rows(name)
        italic = lambda text: f"<i>{html.escape(text)}</i>" if text else ""
        code = lambda text: f"<code>{html.escape(text)}</code>" if text else ""
        small = lambda text: f" <small>{html.escape(text)}</small>" if text else ""
        if name == "tuberculosis":
            head = ("Strain", "Set", "Lineage", "Host", "Run", "Reads")
            layout = {"PE": "paired-end", "SE": "single-end"}
            body, sets = [], {}
            for r in rows:
                key = "case" if r["set"].startswith("case") else "reference"
                sets[key] = sets.get(key, 0) + 1
                lineage = (html.escape(r["lineage"]) + small(r["sublineage"]) if key == "reference"
                           else '<span class="na">to find out</span>')
                cells = (f'<th scope="row">{html.escape(r["strain"])}</th>',
                         f'<td><span class="set set--{key}">{key}</span></td>',
                         f"<td>{lineage}</td>", f'<td>{italic(r["host"])}</td>',
                         f'<td>{code(r["run"])}</td>', f'<td>{layout.get(r["layout"], html.escape(r["layout"]))}</td>')
                body.append(f'<tr data-set="{key}">' + "".join(cells) + "</tr>")
            picks = ('<div class="strains__sets" role="group" aria-label="Which strains to show">'
                     f'<button type="button" class="pick is-on" data-set="" aria-pressed="true">All <b>{len(rows)}</b></button>'
                     f'<button type="button" class="pick pick--case" data-set="case" aria-pressed="false">Cases to investigate <b>{sets.get("case", 0)}</b></button>'
                     f'<button type="button" class="pick pick--reference" data-set="reference" aria-pressed="false">Reference strains <b>{sets.get("reference", 0)}</b></button>'
                     "</div>")
            what, hint = "The tuberculosis sequences", "Filter by strain, host or run"
        elif name == "efaecium":
            head = ("ID", "Host", "Source", "Clade", "ST", "Run", "Platform",
                    "Assembly", "Contigs", "Length")
            body = []
            for r in rows:
                length = f'{int(r["assembly_length_bp"]) / 1e6:.2f} Mb' if r["assembly_length_bp"] else ""
                cells = (f'<th scope="row">{html.escape(r["id"])}</th>',
                         f'<td>{italic(r["host"])}</td>', f'<td>{html.escape(r["isolation_source"])}</td>',
                         f'<td>{html.escape(r["clade"])}</td>',
                         f'<td>{html.escape(r["ST"])}</td>', f'<td>{code(r["run"])}</td>',
                         f'<td>{html.escape(r["platform"])}</td>', f'<td>{code(r["assembly_accession"])}</td>',
                         f'<td>{html.escape(r["assembly_contigs"])}</td>', f"<td>{length}</td>")
                body.append("<tr>" + "".join(cells) + "</tr>")
            picks = ""
            what, hint = "The Enterococcus faecium sequences", "Filter by id, host, source or run"
        else:
            sys.exit(f"{page.file}: there is no table of strains for {name}")
        files = "".join(
            self.original(page, f"data/ONE-BAG_{name}_strains{ext}", label, f"ONE-BAG_{name}_strains{ext}",
                          source=DATA / f"ONE-BAG_{name}_strains{ext}")
            for ext, label in ((".xlsx", "The table, as Excel"), (".tsv", "The table, as text"))
            if (DATA / f"ONE-BAG_{name}_strains{ext}").is_file())
        return (f'<div class="strains" data-strains data-n="{len(rows)}">'
                f'<div class="strains__bar">{picks}'
                f'<label class="strains__find">{art.icon("search")}'
                f'<input type="search" placeholder="{hint}" aria-label="Filter the table" autocomplete="off" spellcheck="false"></label></div>'
                f'<div class="table-wrap strains__wrap" tabindex="0" role="region" aria-label="{what}">'
                '<table class="strains__table"><thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in head)
                + "</tr></thead><tbody>" + "".join(body) + "</tbody></table></div>"
                f'<p class="strains__count" aria-live="polite">{len(rows)} strains</p>'
                f'<div class="dls">{files}</div></div>')

    # -- small pieces --------------------------------------------------------

    def owner_badge(self, m) -> str:
        who = (m.group("who") if hasattr(m, "group") else m).strip()
        t = self.trainers.get(who)
        if not t:
            return f'<span class="who who--tbc" title="Not decided yet">{html.escape(who)}</span>'
        return (f'<span class="who" style="--who:{t["colour"]}" '
                f'title="{html.escape(t["name"])}">{html.escape(who)}</span>')

    def owners_html(self, page: Page, names: bool = True) -> str:
        if not page.owners:
            return ""
        badges = "".join(self.owner_badge(o) for o in page.owners)
        if not names:
            return f'<span class="whos">{badges}</span>'
        text = " and ".join(html.escape(self.trainers[o]["name"]) for o in page.owners)
        return f'<span class="whos">{badges}</span><span class="whos__names">{text}</span>'

    def trainer_cards(self) -> str:
        cards = []
        for t in self.cfg["trainer"]:
            days = sorted({p.section["day"] for p in self.pages
                           if t["initials"] in p.owners and p.section.get("day")})
            on = ("Day " + " and ".join(str(d) for d in days)) if days else ""
            cards.append(
                f'<li class="trainer" style="--who:{t["colour"]}">'
                f'<span class="trainer__av" aria-hidden="true">{html.escape(t["initials"])}</span>'
                f'<span class="trainer__name">{html.escape(t["name"])}</span>'
                f'<span class="trainer__where">{html.escape(t["where"])}</span>'
                + (f'<span class="trainer__days">{on}</span>' if on else "") + "</li>")
        return '<ul class="trainers">' + "".join(cards) + "</ul>"

    def daybar(self) -> str:
        """How every day runs, as one bar from 09:30 to 17:30."""
        blocks = [("theory", "Theory", "09:30", 75), ("break", "Coffee", "10:45", 30),
                  ("practical", "Practical", "11:15", 105), ("break", "Lunch", "13:00", 60),
                  ("theory", "Theory", "14:00", 75), ("break", "Coffee", "15:15", 30),
                  ("practical", "Practical", "15:45", 105)]
        said = ", ".join(f"{name.lower()} at {at}" for _, name, at, _ in blocks)
        cells = "".join(
            f'<li class="daybar__b daybar__b--{kind}" style="--min:{mins}">'
            f'<span class="daybar__at">{at}</span><span class="daybar__name">{name}</span>'
            f'<span class="daybar__len">{mins} min</span></li>'
            for kind, name, at, mins in blocks)
        return (f'<ol class="daybar" aria-label="A day of the course: {said}, and the day ends at 17:30">'
                f'{cells}</ol>')

    def start_cards(self, page: Page) -> str:
        section = next(s for s in self.cfg["section"] if s.get("start"))
        blurbs = {e["file"]: e.get("blurb", "") for e in section["pages"]}
        cards = []
        for n, p in enumerate([q for q in self.pages if q.section is section], 1):
            cards.append(
                f'<li><a class="startcard" href="{rel(page.url, p.url)}">'
                f'<span class="startcard__n">{n}</span>{art.icon(p.icon or "book")}'
                f'<b>{html.escape(p.nav)}</b><span>{html.escape(blurbs.get(p.file, ""))}</span></a></li>')
        return '<ol class="startcards">' + "".join(cards) + "</ol>"

    @staticmethod
    def long_date(iso: str) -> str:
        d = dt.date.fromisoformat(iso)
        return d.strftime("%A ") + str(d.day) + d.strftime(" %B %Y")

    @staticmethod
    def short_date(iso: str) -> tuple[str, str]:
        d = dt.date.fromisoformat(iso)
        return d.strftime("%a"), f"{d.day} {d.strftime('%b')}"

    def sessions_of(self, section: dict) -> list[Page]:
        return sorted([p for p in self.pages if p.section is section and p.session and not p.part],
                      key=lambda p: p.start)

    @staticmethod
    def state_chip(p: Page) -> str:
        return f'<span class="has">{art.icon("check")}{p.state}</span>' if p.state else ""

    def session_row(self, page: Page, p: Page, who: bool = False) -> str:
        """One session as a line: its time, what it is, its title."""
        owners = self.owners_html(p, names=False) if who else ""
        return (f'<a class="row row--{p.kind}" href="{rel(page.url, p.url)}" data-session="{p.session["id"]}">'
                f'<span class="row__time">{p.start[11:16]}</span>'
                f'<span class="row__kind">{p.kind.title()} <span class="row__num">{p.number}</span>'
                f'{self.state_chip(p)}</span>'
                f'<span class="row__title">{html.escape(p.nav)}</span>{owners}</a>')

    # -- the pages that list sessions ------------------------------------------

    def day_page(self, section: dict) -> Page:
        return next(p for p in self.pages if p.section is section and p.kind == "day")

    def week(self, page: Page) -> str:
        """The home page: the eight stops of the week, day by day."""
        days = []
        for section in self.days:
            dow, date = self.short_date(section["date"])
            title = section["title"].split(": ", 1)[1]
            stops = []
            for stop in [s for s in self.cfg["stop"] if s["day"] == section["day"]]:
                rows = "".join(self.session_row(page, p) for p in self.sessions_of(section) if p.stop is stop)
                tools = " &middot; ".join(html.escape(t) for t in stop["tools"])
                stops.append(
                    f'<li class="stop" data-stop="{stop["n"]}">'
                    f'<div class="stop__art">{art.stop(stop["art"])}<h3 class="stop__n">{stop["n"]}</h3></div>'
                    f'<div class="stop__body">{rows}'
                    f'<p class="stop__tools">{tools}</p></div></li>')
            days.append(
                f'<li class="wday" data-day="{section["date"]}">'
                f'<a class="wday__head" href="{rel(page.url, self.day_page(section).url)}">'
                f'<span class="wday__date"><b>{dow}</b>{date}</span>'
                f'<span class="wday__title"><small>Day {section["day"]}</small>{html.escape(title)}</span>'
                f'{art.icon("right")}</a>'
                f'<ol class="stops">{"".join(stops)}</ol></li>')
        return f'<ol class="week">{"".join(days)}</ol>'

    def timeline(self, page: Page) -> str:
        """A day page: its four sessions and the breaks between them."""
        items, prev = [], None
        for p in self.sessions_of(page.section):
            if prev is not None and prev.end[11:16] != p.start[11:16]:
                lunch = prev.end[11:16] == "13:00"
                items.append(
                    f'<li class="tl tl--break"><span class="tl__time">{prev.end[11:16]}</span>'
                    f'<span class="tl__break">{art.icon("lunch" if lunch else "coffee")}'
                    f'{"Lunch, on site" if lunch else "Coffee"}</span></li>')
            tools = ""
            if p.kind == "practical":
                tools = ('<span class="card__tools">' +
                         "".join(f"<span>{html.escape(t)}</span>" for t in p.stop["tools"]) + "</span>")
            items.append(
                f'<li class="tl tl--{p.kind}" data-session="{p.session["id"]}">'
                f'<span class="tl__time">{p.start[11:16]}<small>to {p.end[11:16]}</small></span>'
                f'<a class="card card--{p.kind}" href="{rel(page.url, p.url)}">'
                f'<span class="card__kind">{p.kind.title()} {p.number}{self.state_chip(p)}</span>'
                f'<span class="card__title">{html.escape(p.nav)}</span>'
                f'<span class="card__who">{self.owners_html(p)}</span>{tools}</a></li>')
            prev = p
        return f'<ol class="timeline">{"".join(items)}</ol>'

    def hub(self, page: Page, kind: str) -> str:
        """The page of every talk or of every practical, by day."""
        out = []
        for section in self.days:
            rows = "".join(f"<li>{self.session_row(page, p, who=True)}</li>"
                           for p in self.sessions_of(section) if p.kind == kind)
            dow, date = self.short_date(section["date"])
            out.append(f'<section class="hubday"><h2 id="{kind}-day-{section["day"]}">'
                       f'<small>{dow} {date}</small>{html.escape(section["title"])}</h2>'
                       f'<ul class="hub">{rows}</ul></section>')
        return "".join(out)

    # -- pieces of the shell ------------------------------------------------

    def day_tabs(self, page: Page) -> str:
        tabs = []
        for section in self.days:
            dow, date = self.short_date(section["date"])
            cur = ' aria-current="true"' if page.section is section else ""
            tabs.append(f'<a class="tab" href="{rel(page.url, self.day_page(section).url)}" '
                        f'data-day="{section["date"]}"{cur}>'
                        f'<b>{dow} {date.split()[0]}</b><span>{html.escape(section["tab"])}</span></a>')
        return f'<nav class="tabs" aria-label="The four days">{"".join(tabs)}</nav>'

    def menu(self, page: Page) -> str:
        """Every page of the site, in one panel."""
        def link(p: Page) -> str:
            here = p is page or (page.part and page.parts and page.parts[0] is p)
            cur = ' aria-current="page"' if here else ""
            dot = f'<i class="dot dot--{p.kind}"></i>' if p.session else ""
            num = f'<span class="menu__num">{p.session["id"]}</span>' if p.session else ""
            return (f'<li><a href="{rel(page.url, p.url)}"{cur}>{dot}{num}'
                    f'<span>{html.escape(p.nav)}</span></a></li>')

        cols = []
        for section in self.cfg["section"]:
            if section.get("day"):
                dow, date = self.short_date(section["date"])
                head = (f'<a class="menu__head" href="{rel(page.url, self.day_page(section).url)}">'
                        f'<small>{dow} {date}</small>{html.escape(section["title"])}</a>')
                items = "".join(link(p) for p in [
                    *(q for q in self.pages if q.section is section and q.file and q.kind != "day"),
                    *self.sessions_of(section)])
            else:
                head = f'<p class="menu__head">{html.escape(section["title"])}</p>'
                items = "".join(link(p) for p in self.pages if p.section is section)
            cls = "menu__col" + (" menu__col--trainers" if section.get("trainers") else "")
            cols.append(f'<div class="{cls}">{head}<ul>{items}</ul></div>')
        return "".join(cols)

    def strip(self, page: Page) -> str:
        """Where a session is in the week: sixteen marks, this one filled."""
        days = []
        for section in self.days:
            dow, _ = self.short_date(section["date"])
            marks = []
            for p in self.sessions_of(section):
                cur = ' aria-current="page"' if p.session is page.session else ""
                label = html.escape(f"{p.kind.title()} {p.number}: {p.nav}, {p.start[11:16]}")
                marks.append(f'<a class="strip__s strip__s--{p.kind}" href="{rel(page.url, p.url)}" '
                             f'title="{label}" aria-label="{label}"{cur}></a>')
            here = " is-here" if page.section is section else ""
            days.append(f'<span class="strip__day{here}"><b>{dow}</b>{"".join(marks)}</span>')
        return f'<nav class="strip" aria-label="This session in the week">{"".join(days)}</nav>'

    def header(self, page: Page) -> str:
        s = page.section
        if page.session:
            dow, date = self.short_date(s["date"])
            tools = ""
            if page.kind == "practical":
                tools = ('<p class="head__tools">' + art.icon("tools") +
                         "".join(f"<span>{html.escape(x)}</span>" for x in page.stop["tools"]) + "</p>")
            partner = next((p for p in self.pages if p.stop is page.stop and p.session
                            and p.kind != page.kind and not p.part), None)
            pair = ""
            if partner:
                words = "The talk before it" if page.kind == "practical" else "The practical after it"
                pair = (f'<p class="head__pair">{words}: <a href="{rel(page.url, partner.url)}">'
                        f'{partner.kind.title()} {partner.number}, {html.escape(partner.nav)}</a></p>')
            return f'''
<header class="head head--{page.kind}">
  <div class="wrap head__in">
    <div class="head__text">
      <p class="head__crumb"><a href="{rel(page.url, self.day_page(s).url)}">{art.icon("left")}Day {s["day"]} &middot; {dow} {date}</a></p>
      <p class="head__kind"><span class="chip chip--{page.kind}">{page.kind.title()} {page.number}</span><span class="head__when">{art.icon("clock")}{page.start[11:16]} to {page.end[11:16]}</span><span class="head__len">{MINUTES[page.kind]} min</span></p>
      <h1>{html.escape(page.name)}</h1>
      <p class="head__who">{self.owners_html(page)}</p>
      {tools}{pair}
    </div>
    <div class="head__art">{art.stop(page.stop["art"])}</div>
  </div>
  <div class="wrap">{self.strip(page)}</div>
</header>'''
        if page.kind == "day":
            return f'''
<header class="head head--day">
  <div class="wrap head__in">
    <div class="head__text">
      <p class="head__kind"><span class="chip">Day {s["day"]}</span><span class="head__when">{art.icon("calendar")}{self.long_date(s["date"])}</span><span class="head__len">09:30 to 17:30</span></p>
      <h1>{html.escape(s["title"].split(": ", 1)[1])}</h1>
      <p class="head__lead">{html.escape(s["blurb"])}</p>
    </div>
    <div class="head__art head__art--pair">{"".join(art.stop(st["art"]) for st in self.cfg["stop"] if st["day"] == s["day"])}</div>
  </div>
</header>'''
        return f'''
<header class="head head--page">
  <div class="wrap head__in">
    <div class="head__text">
      <p class="head__kind"><span class="chip">{html.escape(s["title"])}</span></p>
      <h1>{html.escape(page.title)}</h1>
    </div>
  </div>
</header>'''

    def home_header(self, page: Page) -> str:
        site = self.cfg["site"]
        day1 = self.day_page(self.days[0])
        start = next(p for p in self.pages if p.section.get("start"))
        return f'''
<header class="hero">
  <div class="wrap hero__in">
    <div class="hero__text">
      <p class="lab hero__kicker">The course site</p>
      <img class="hero__logo on-light" src="{rel(page.url, "assets/logo-full.svg")}" width="1536" height="400" alt="ONE-BAG: {html.escape(site["tagline"])}, from sequence analysis to surveillance and biological insights">
      <img class="hero__logo on-dark" src="{rel(page.url, "assets/logo-full-dark.svg")}" width="1536" height="400" alt="" aria-hidden="true">
      <h1>{html.escape(site["headline"])}</h1>
      <p class="hero__lead">{html.escape(site["lead"])}</p>
      <p class="hero__go">
        <a class="btn btn--primary" href="{rel(page.url, day1.url)}">Open day 1{art.icon("right")}</a>
        <a class="btn" href="{rel(page.url, start.url)}">Start here</a>
      </p>
    </div>
    <div class="hero__art">{art.bag("happy", "hero__bag")}</div>
    <dl class="facts">
      <div><dt>Dates</dt><dd>{html.escape(site["when"])}</dd></div>
      <div><dt>Where</dt><dd>{html.escape(site["where"])}</dd></div>
      <div><dt>Hours</dt><dd>{html.escape(site["hours"])}</dd></div>
      <div><dt>Sessions</dt><dd>{html.escape(site["count"])}</dd></div>
    </dl>
  </div>
</header>
<div class="wrap">
  {self.home_boxes(page)}
  <section class="now" id="now" aria-live="polite" hidden></section>
  <section class="weeksec" aria-labelledby="week-title">
    <h2 id="week-title">The week, stop by stop</h2>
    <p class="weeksec__lead">Eight stops in four days. Each stop is a talk, then the practical that puts it to work.</p>
    {self.week(page)}
  </section>
</div>'''

    def home_boxes(self, page: Page) -> str:
        """A box on the home page for each page of docs/ that site.toml gives a
        "home" text: what it is, a link to it, and the files of the slides it
        shows, when slides.py --offer kept them, to download from here too."""
        boxes = []
        for p in self.pages:
            if not p.home:
                continue
            files, decks = [], re.findall(r'<div class="ob-deck" data-deck="([A-Za-z0-9._/-]+)"></div>',
                                          (DOCS / p.file).read_text(encoding="utf-8"))
            for key in decks:
                d = SLIDES / key
                info = json.loads((d / "deck.json").read_text(encoding="utf-8")) if (d / "deck.json").is_file() else {}
                for name in (info.get("file"), info.get("pdf")):
                    if name and (d / name).is_file():
                        f = d / name
                        kind = DECKS.get(f.suffix.lower(), f.suffix.lstrip(".").upper())
                        files.append(self.original(page, f"{d.relative_to(ROOT).as_posix()}/{name}",
                                                   f"{kind}, {human_size(f.stat().st_size)}", name, source=f))
            says = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", html.escape(p.home))
            go = "See the slides" if decks else "Open the page"
            dls = f'<div class="dls">{"".join(files)}</div>' if files else ""
            boxes.append(f'<section class="homebox" aria-label="{html.escape(p.nav)}"><div class="homebox__text">'
                         f'<p class="lab">{html.escape(p.nav)}</p><p class="homebox__says">{says} '
                         f'<a href="{rel(page.url, p.url)}">{go}</a></p></div>{dls}</section>')
        return "".join(boxes)

    def rail(self, page: Page) -> str:
        """The list beside a long page: the parts of a guide, or the headings."""
        if page.rail:
            items = []
            for part in page.rail:
                mins = f'<small>{part["min"]}</small>' if part["min"] else ""
                if part["kind"] == "exercise":
                    steps = "".join(
                        f'<li><a href="#step-{n.replace(".", "-")}"><span class="rail__sn">{n}</span>'
                        f'<span>{title}</span></a></li>' for n, title in part["steps"])
                    items.append(
                        f'<li class="rail__i rail__i--exercise"><a href="#{part["id"]}">'
                        f'<span class="rail__n">{part["number"]}</span><span>{part["title"]}</span>{mins}</a>'
                        f'<ol class="rail__steps">{steps}</ol></li>')
                else:
                    items.append(f'<li class="rail__i"><a href="#{part["id"]}">'
                                 f'<span>{part["title"]}</span>{mins}</a></li>')
            title = "In this practical"
            progress = ('<div class="rail__progress" hidden><span class="rail__bar"><i></i></span>'
                        '<span class="rail__count"></span></div>')
        elif len(page.toc) >= 3:
            def label(h):   # the heading as it is written, so a species name keeps its italics
                return re.sub(r"<a .*?</a>", "", h.get("html") or html.escape(html.unescape(h["name"])))
            def step(h):    # a step the reader can tick gets a tick here too once it is done
                return ' class="rail__step"' if h["id"] in page.steps else ""
            items = []
            for h in page.toc:
                kids = "".join(f'<li><a href="#{c["id"]}"{step(c)}><span>{label(c)}</span></a></li>'
                               for c in h["children"])
                sub = f'<ol class="rail__steps">{kids}</ol>' if kids else ""
                items.append(f'<li class="rail__i"><a href="#{h["id"]}"{step(h)}><span>{label(h)}</span></a>{sub}</li>')
            title = "On this page"
            progress = ('<div class="rail__progress" hidden><span class="rail__bar"><i></i></span>'
                        '<span class="rail__count"></span></div>') if page.steps else ""
        else:
            return ""
        return (f'<aside class="rail" id="rail" aria-label="{title}">'
                f'<button class="rail__toggle" type="button" aria-expanded="false" aria-controls="rail-list">'
                f'{art.icon("list")}<span class="rail__where">{title}</span>'
                f'<span class="rail__mini"></span>{art.icon("down")}</button>'
                f'<div class="rail__body" id="rail-list"><p class="rail__title">{title}</p>{progress}'
                f'<ol class="rail__list">{"".join(items)}</ol></div></aside>')

    def pager(self, page: Page) -> str:
        i = self.pages.index(page)
        prev = self.pages[i - 1] if i > 0 else None
        nxt = self.pages[i + 1] if i + 1 < len(self.pages) else None

        def link(p, cls, label, ic):
            if not p:
                return "<span></span>"
            words = f"{p.kind.title()} {p.number}: {p.nav}" if p.number else p.nav
            if p.parts:
                words += f", part {p.part or 1}"
            return (f'<a class="pager__{cls}" href="{rel(page.url, p.url)}" rel="{cls}">'
                    f'<span class="pager__dir">{art.icon(ic)}{label}</span>'
                    f'<span class="pager__title">{html.escape(words)}</span></a>')
        return (f'<nav class="pager wrap" aria-label="Previous and next page">'
                f'{link(prev, "prev", "Previous", "left")}{link(nxt, "next", "Next", "right")}</nav>')

    def asset(self, page: Page, name: str) -> str:
        """The address of a file in assets/, with a fingerprint of its content:
        when the file changes its address changes, so no browser keeps an old one."""
        if name not in self._prints:
            data = (self.data_js().encode("utf-8") if name == "data.js"
                    else (THEME / name).read_bytes())
            self._prints[name] = hashlib.sha1(data).hexdigest()[:8]
        return rel(page.url, f"assets/{name}") + "?v=" + self._prints[name]

    def shell(self, page: Page) -> str:
        site = self.cfg["site"]
        root = rel(page.url, "")
        home = rel(page.url, self.pages[0].url)
        preload = (
            f'<link rel="preload" href="{rel(page.url, "assets/fonts/")}fira-sans-400.woff2" as="font" type="font/woff2" crossorigin>\n'
            f'<link rel="preload" href="{rel(page.url, "assets/fonts/")}source-serif-700.woff2" as="font" type="font/woff2" crossorigin>\n')
        title = site["title"] if page.kind == "home" else f'{page.title} | {site["title"]}'
        described = site["tagline"] + ". " + site["lead"]
        # what a chat or a social network shows of a link to this page: its title, a line and the card
        base = site.get("url", "").rstrip("/")
        shared = "" if not base else (
            f'<link rel="canonical" href="{base}/{page.url}">\n'
            '<meta property="og:type" content="website">\n'
            f'<meta property="og:site_name" content="{html.escape(site["title"])}">\n'
            f'<meta property="og:title" content="{html.escape(title)}">\n'
            f'<meta property="og:description" content="{html.escape(described)}">\n'
            f'<meta property="og:url" content="{base}/{page.url}">\n'
            f'<meta property="og:image" content="{base}/assets/card.png">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta property="og:image:alt" content="{html.escape(site["title"] + ". " + site["tagline"] + ". " + site["headline"])}">\n'
            '<meta name="twitter:card" content="summary_large_image">\n')
        header = self.home_header(page) if page.kind == "home" else self.header(page)
        rail = "" if page.kind == "home" else self.rail(page)
        trainers = page.section.get("trainers")
        note = ('<p class="for-trainers">' + art.icon("people") +
                'This page is for the trainers. Participants can skip it.</p>') if trainers else ""
        source = page.authored or (f"docs/{page.file}" if page.file else "")
        edit = (f'<p class="edit"><a href="{html.escape(site["edit"] + quote(source))}">{art.icon("edit")}'
                'Edit this page on GitHub</a></p>') if source else ""
        body_cls = (f"kind-{page.kind}" + (" is-trainers" if trainers else "")
                    + (" has-rail" if rail else "") + (" is-guide" if page.rail else ""))
        token = f' data-folder-token="{html.escape(page.folder_token)}"' if page.folder_token else ""
        authored = f' data-authored="{html.escape(page.authored)}"' if page.authored else ""
        trainers_section = next((s for s in self.cfg["section"] if s.get("trainers")), None)
        for_trainers = ""
        if trainers_section:
            first = next(p for p in self.pages if p.section is trainers_section)
            for_trainers = f' &middot; <a href="{rel(page.url, first.url)}">For trainers</a>'
        return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(described)}">
{shared}<link rel="icon" href="{rel(page.url, "assets/favicon.svg")}" type="image/svg+xml">
{preload}<link rel="stylesheet" href="{self.asset(page, "style.css")}">
<script>(function(){{var t=null;try{{t=localStorage.getItem("ob-theme");}}catch(e){{}}document.documentElement.dataset.theme=t==="dark"?"dark":"light";}})();</script>
</head>
<body class="{body_cls}" data-root="{root}" data-page="{page.url}"{token}>
<a class="skip" href="#main">Skip to the content</a>
<header class="top">
  <div class="top__in">
    <a class="brand" href="{home}" aria-label="ONE-BAG 2026, the home page"><img src="{rel(page.url, "assets/logo.svg")}" width="926" height="476" alt=""><span class="brand__name">ONE-BAG<small>2026</small></span></a>
    {self.day_tabs(page)}
    <a class="nowpill" id="nowpill" hidden></a>
    <button class="tb search-open" type="button" aria-label="Search the course" aria-keyshortcuts="/">{art.icon("search")}<span class="tb__label">Search</span><kbd>/</kbd></button>
    <button class="tb theme-toggle" type="button" aria-label="Switch between light and dark">{art.icon("moon", "ic--moon")}{art.icon("sun", "ic--sun")}</button>
    <button class="tb menu-open" type="button" aria-expanded="false" aria-controls="menu">{art.icon("menu")}<span class="tb__label">All pages</span></button>
  </div>
</header>
<div class="menu" id="menu" hidden>
  <nav class="menu__in wrap" aria-label="All the pages of the course">
    <div class="menu__top"><a class="menu__home" href="{home}">{art.icon("home")}Home</a><button class="tb menu-close" type="button">{art.icon("close")}<span class="tb__label">Close</span></button></div>
    <div class="menu__cols">{self.menu(page)}</div>
  </nav>
</div>
<main id="main" tabindex="-1">
  {header}
  <div class="wrap layout">
    {rail}
    <article class="prose"{authored}>
      {note}
      {page.body}
      {edit}
    </article>
  </div>
  {self.pager(page)}
</main>
<footer class="foot">
  <div class="wrap foot__in">
    {art.bag("happy", "foot__bag")}
    <div>
      <p>{html.escape(site["footer"])}</p>
      <p><a href="{site["repo"]}">The course repository</a> &middot; <a href="{site["website"]}">The public course website</a>{for_trainers}</p>
    </div>
  </div>
</footer>
<div class="search" id="search" hidden>
  <div class="search__box" role="dialog" aria-modal="true" aria-label="Search the course">
    <label class="search__field">{art.icon("search")}
      <input type="search" id="search-input" placeholder="Search sessions, tools, words..." autocomplete="off" spellcheck="false">
      <kbd>Esc</kbd></label>
    <ul class="search__results" id="search-results" role="listbox"></ul>
    <p class="search__hint">Type at least two letters. Enter opens the first result.</p>
  </div>
</div>
<script src="{self.asset(page, "data.js")}"></script>
<script src="{self.asset(page, "app.js")}"></script>
</body>
</html>
'''

    # -- the whole site ------------------------------------------------------

    def data_js(self) -> str:
        sessions = [{
            "id": p.session["id"], "n": p.number, "kind": p.kind, "title": p.nav, "url": p.url,
            "start": p.start, "end": p.end, "who": p.owners,
        } for p in self.pages if p.session and not p.part]
        search = []
        for p in self.pages:
            where = (f"{p.kind.title()} {p.number}: " if p.number else "") + p.nav
            for anchor, head, text in p.search:
                search.append({"u": p.url + (f"#{anchor}" if anchor else ""), "t": head,
                               "s": where if (anchor or p.session) else p.section["short"], "x": text,
                               "r": 1 if p.section.get("trainers") else 0})
        site = self.cfg["site"]
        start = next(p for p in self.pages if p.section.get("start"))
        data = {"sessions": sessions, "search": search, "start": start.url,
                "first": site["first_day"], "last": site["last_day"], "offset": site["utc_offset"]}
        return "window.OB=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"

    def build(self) -> None:
        # the sessions first: a page of docs/ may list them, with what each one has
        pages: list[Page] = []
        for page in self.pages:
            pages.append(page)
            if page.session:
                pages.extend(self.convert_session(page))
        self.pages = pages
        for page in self.pages:
            if page.file:
                self.convert_doc(page)
        if self.errors:
            sys.exit("build stopped:\n  " + "\n  ".join(self.errors))
        # The pieces that need every page read: the switch between parts, the
        # box for the folder, and the lists of sessions.
        for page in self.pages:
            if page.session and not page.rail:
                self.finish_parts(page)
            for kind in ("theory", "practical"):
                marker = f'<div class="ob-hub" data-kind="{kind}"></div>'
                if marker in page.body:
                    page.body = page.body.replace(marker, self.hub(page, kind))
            if '<div class="ob-timeline"></div>' in page.body:
                page.body = page.body.replace('<div class="ob-timeline"></div>', self.timeline(page))
            left = re.search(r'<div class="ob-[a-z]+"[^>]*></div>', page.body)
            if left:
                self.errors.append(f"{page.file or page.url}: nothing fills in {left.group(0)}")
        if self.errors:
            sys.exit("build stopped:\n  " + "\n  ".join(self.errors))
        out = self.out
        if out.exists():
            shutil.rmtree(out)
        (out / "assets" / "fonts").mkdir(parents=True)
        for name in THEME_FILES:
            shutil.copy2(THEME / name, out / "assets" / name)
        (out / "assets" / "data.js").write_text(self.data_js(), encoding="utf-8")
        for site_path, src in sorted(self.assets.items()):
            dest = out / site_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
        for site_path, data in sorted(self.generated.items()):
            dest = out / site_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        for page in self.pages:
            dest = out / page.url / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(self.shell(page), encoding="utf-8")
        self.not_found()
        (out / ".nojekyll").write_text("", encoding="utf-8")

        sessions = [p for p in self.pages if p.session and not p.part]
        print(f"built {len(self.pages)} pages into {self.out.relative_to(ROOT)}/ as of {self.today}"
              + (" with every session open" if self.open_all else ""))
        for label, test in (("with a guide", lambda p: p.state == "Guide"),
                            ("with slides or notes", lambda p: p.state in ("Slides", "Notes")),
                            ("closed until their day", lambda p: not p.open),
                            ("with nothing yet", lambda p: p.open and not p.state)):
            ids = [p.session["id"] for p in sessions if test(p)]
            print(f"  {label}: {', '.join(ids) or 'none'}")
        for p in sessions:
            if p.open and p.state == "Guide":
                for item in p.session.get("inputs", []):
                    if (p.session["id"], item["name"]) not in self.inputs_seen:
                        self.notes.append(f"session {p.session['id']}: no command uses the input "
                                          f"{item['name']} of site.toml, so it has no box")
        for note in dict.fromkeys(self.notes):
            print(f"  note: {note}")

    def not_found(self) -> None:
        """GitHub Pages serves 404.html at any depth, so its links are absolute
        from the site root. The root is read from the address at run time."""
        site = self.cfg["site"]
        (self.out / "404.html").write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | {html.escape(site["title"])}</title>
<script>
var p=location.pathname.split("/"),root=location.hostname.endsWith("github.io")&&p.length>2?"/"+p[1]+"/":"/";
document.write('<base href="'+root+'">');
(function(){{var t=null;try{{t=localStorage.getItem("ob-theme");}}catch(e){{}}document.documentElement.dataset.theme=t==="dark"?"dark":"light";}})();
</script>
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/style.css">
</head><body class="kind-404" data-root="">
<main class="lost">
  {art.bag("sleepy", "lost__bag")}
  <h1>This page is not in the bag</h1>
  <p>It may have been renamed. Every session is one click away from the home page.</p>
  <p><a class="btn btn--primary" href="./">Back to the course home</a></p>
</main>
</body></html>
''', encoding="utf-8")


def serve() -> None:
    import functools
    import http.server
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler) as httpd:
        print("serving site/ on http://127.0.0.1:8000 (Ctrl+C to stop)")
        httpd.serve_forever()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--serve", action="store_true", help="serve site/ after building")
    ap.add_argument("--all", action="store_true",
                    help="show every session, also the ones whose day has not come (never for the public site)")
    ap.add_argument("--date", default="", metavar="YYYY-MM-DD",
                    help="build the site as it is on that day (default: today in Valencia)")
    args = ap.parse_args()
    if args.date:
        dt.date.fromisoformat(args.date)
    Builder(load_config(), today=args.date, open_all=args.all).build()
    if args.serve:
        serve()


if __name__ == "__main__":
    main()
