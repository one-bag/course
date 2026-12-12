#!/usr/bin/env python3
"""Make a lighter copy of the heavy pictures of the guides.

    python3 pictures.py           every heavy picture that is new or has changed
    python3 pictures.py --check   say what is missing or old, change nothing

A screenshot saved as PNG can weigh more than the rest of its page. For every
picture under sessions/ of 150 kB or more, this script writes a WebP copy with
the same number of pixels into light/, and build.py shows that copy in the
page. A click on the picture opens the original, and the zip of the session
carries the original too. The originals are only read, never changed.

    light/<ID>/<path of the picture>.webp   the copy
    light/pictures.json                     what each copy was made from

The copies are kept in the repository, so the site builds without Pillow.
A copy that is not at least a third lighter than its original is not kept.

Needs Pillow.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SESSIONS = ROOT / "sessions"
LIGHT = ROOT / "light"
INDEX = LIGHT / "pictures.json"
HEAVY = 150_000          # bytes: lighter pictures are shown as they are
WIDEST = 2000            # pixels: a wider picture is made this wide
QUALITY = 86
KINDS = {".png", ".jpg", ".jpeg"}


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def heavy() -> list[Path]:
    return sorted(f for f in SESSIONS.rglob("*") if f.is_file() and f.suffix.lower() in KINDS
                  and f.stat().st_size >= HEAVY)


def copy_of(source: Path) -> Path:
    return LIGHT / (source.relative_to(SESSIONS).as_posix() + ".webp")


def make(source: Path, dest: Path) -> int:
    from PIL import Image
    with Image.open(source) as im:
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        if im.width > WIDEST:
            im = im.resize((WIDEST, round(im.height * WIDEST / im.width)), Image.LANCZOS)
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, "WEBP", quality=QUALITY, method=6)
    return dest.stat().st_size


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="say what is missing or old and change nothing")
    args = ap.parse_args()
    index = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.is_file() else {}
    wanted, todo = {}, 0
    for source in heavy():
        key = source.relative_to(ROOT).as_posix()
        dest = copy_of(source)
        was = index.get(key)
        fresh = bool(was) and was["md5"] == md5(source) and (dest.is_file() or not was.get("light"))
        if fresh:
            wanted[key] = was
            print(f"  ready       {key}")
            continue
        todo += 1
        if args.check:
            print(f"  {'old' if was else 'missing':<11} {key}")
            continue
        size, small = source.stat().st_size, make(source, dest)
        if small > size * 2 / 3:           # not worth a second file
            dest.unlink()
            wanted[key] = {"md5": md5(source), "bytes": size}
            print(f"  kept as is  {key}")
            continue
        wanted[key] = {"md5": md5(source), "bytes": size,
                       "light": dest.relative_to(ROOT).as_posix(), "light_bytes": small}
        print(f"  made        {key}: {size / 1e3:.0f} kB to {small / 1e3:.0f} kB")
    if args.check:
        return 1 if todo else 0
    # a copy whose picture is gone, or is no longer heavy, goes too
    for key, was in index.items():
        if key not in wanted and was.get("light") and (ROOT / was["light"]).is_file():
            (ROOT / was["light"]).unlink()
            print(f"  removed     {was['light']}")
    if wanted or INDEX.is_file():
        LIGHT.mkdir(exist_ok=True)
        INDEX.write_text(json.dumps(wanted, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
