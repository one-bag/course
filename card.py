#!/usr/bin/env python3
"""Draw the picture a link to the site shows when it is shared.

    python3 card.py     writes theme/card.png, 1200 by 630

A chat or a social network that is given a link to the site asks the page for a
picture, and takes no SVG. This script lays out the course logo, the headline
of site.toml and the bag on one page and asks a browser for a PNG of it. The
picture is kept in the repository, so the site builds without a browser.

Needs Google Chrome, or another browser of the same family, and Pillow.
"""
from __future__ import annotations

import html
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import art

ROOT = Path(__file__).resolve().parent
THEME = ROOT / "theme"
OUT = THEME / "card.png"
BROWSERS = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "google-chrome", "chromium", "chromium-browser")

PAGE = """<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8">
<link rel="stylesheet" href="{theme}/style.css">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#fff}}
.bag *{{animation:none !important}}
.bag__r,.bag__z{{display:none}}
.card{{position:relative;width:1200px;height:630px;display:grid;grid-template-columns:minmax(0,1fr) 330px;align-items:center;column-gap:30px;padding:0 70px 0 80px;box-sizing:border-box}}
.card::before{{content:"";position:absolute;left:0;right:0;top:0;height:12px;background:var(--loop)}}
.card__logo{{display:block;width:660px;height:auto;margin:0 0 44px -8px}}
.card h1{{margin:0;max-width:13em;font:700 66px/1.08 var(--serif);letter-spacing:-.014em;color:var(--ink);text-wrap:balance}}
.card p{{margin:30px 0 0;font:500 20px/1.3 var(--mono);letter-spacing:.06em;text-transform:uppercase;white-space:nowrap;color:var(--ink-2)}}
.card .bag{{width:330px}}
</style></head><body><div class="card"><div>
<img class="card__logo" src="{theme}/logo-full.svg" alt="">
<h1>{headline}</h1>
<p>{when} &middot; {where}</p>
</div>{bag}</div></body></html>"""


def browser() -> str:
    for b in BROWSERS:
        found = b if Path(b).is_file() else shutil.which(b)
        if found:
            return found
    sys.exit("card.py needs Google Chrome or Chromium to draw the picture")


def main() -> int:
    site = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))["site"]
    page = PAGE.format(theme=THEME.as_uri(), headline=html.escape(site["headline"]),
                       when=html.escape(site["when"]), where=html.escape(site["where"]),
                       bag=art.bag("happy"))
    with tempfile.TemporaryDirectory() as work:
        src, shot = Path(work) / "card.html", Path(work) / "card.png"
        src.write_text(page, encoding="utf-8")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1200,630",
                        "--virtual-time-budget=3000", f"--screenshot={shot}", src.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        from PIL import Image
        with Image.open(shot) as im:
            if im.size != (1200, 630):
                sys.exit(f"the browser drew {im.size[0]} by {im.size[1]}, not 1200 by 630")
            im.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT.relative_to(ROOT)}, {OUT.stat().st_size / 1e3:.0f} kB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
