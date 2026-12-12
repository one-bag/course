#!/usr/bin/env python3
"""Bring the practical guides into this repository, so the site builds from it alone.

    python3 sync_guides.py                      copy from ../onebag-reference-dataset/practicals
    python3 sync_guides.py /path/to/practicals  copy from another folder
    python3 sync_guides.py --check              change nothing, say what would change

The guides of practicals 5, 6 and 8 are written and tested in the practicals
folder, next to their slides and dry runs. That folder stays the place where
they are edited. This script copies what the site needs into guides/:

    guides/p5/guide.md            the guide, as it is
    guides/p5/step_outputs.json   what each block printed in the dry run
    guides/p5/guide.html          the guide as one page, as its own converter wrote it
    guides/p5/img/                only the pictures the guide uses
    guides/guide_html.py          the converter the guides are built with

A picture that a guide takes from outside its own folder keeps its place
relative to the guide: ../snp_tree/results/tree/x.png, written in the guide of
practical 8, is copied to guides/snp_tree/results/tree/x.png.

The converter is copied with one change: its list of species names is written
into the file, because here there is no decks/ folder to read it from. Nothing
else is edited, so a guide reads the same on the site and in guide.html.

Run it again after a guide changes, then build the site.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GUIDES = ROOT / "guides"
DEFAULT_SOURCE = ROOT.parent / "onebag-reference-dataset" / "practicals"

# the folder in the practicals tree, and its short name here
PRACTICALS = {
    "p5": "P5_annotation_and_pangenome",
    "p6": "P6_outbreak_case_studies",
    "p8": "P8_tree_building_and_visualisation",
}
IMAGE = re.compile(r"^!\[[^\]]*\]\((?!https?:)([^)\s]+)\)\s*$", re.M)
EM_DASH = chr(0x2014)

SPECIES_IMPORT = re.compile(
    r"^sys\.path\.insert\(0, .*?\n^from species import NAME as SPECIES_NAME.*?\n", re.M | re.S)


def converter(source: Path) -> str:
    """scripts/build_guide_html.py with the species names written in."""
    text = (source / "scripts" / "build_guide_html.py").read_text(encoding="utf-8")
    species = (source / "decks" / "species.py").read_text(encoding="utf-8")
    genera = re.search(r'^GENERA = (r".*?")$', species, re.M)
    names = re.search(r"^SPECIES = (\(.*?\))$", species, re.M | re.S)
    if not genera or not names:
        sys.exit("decks/species.py: cannot read GENERA and SPECIES")
    inlined = (
        "# Copied from decks/species.py by sync_guides.py: the species names set in italics.\n"
        f"GENERA = {genera.group(1)}\n"
        f"SPECIES = {names.group(1)}\n"
        'SPECIES_NAME = re.compile(rf"\\b(?:{GENERA}(?: {SPECIES})?|[A-Z]\\. {SPECIES})\\b")\n'
    )
    if not SPECIES_IMPORT.search(text):
        sys.exit("scripts/build_guide_html.py: the species import is not where it was")
    text = SPECIES_IMPORT.sub(lambda m: inlined, text, count=1)
    return ("# This file is a copy. Edit scripts/build_guide_html.py in the practicals folder,\n"
            "# then run sync_guides.py here.\n" + text)


def plan(source: Path) -> list[tuple[Path, bytes]]:
    """Every file guides/ should hold, with its bytes."""
    files: list[tuple[Path, bytes]] = [(GUIDES / "guide_html.py", converter(source).encode("utf-8"))]
    for short, folder in PRACTICALS.items():
        src = source / folder
        guide = src / "guide.md"
        if not guide.is_file():
            sys.exit(f"{guide}: not found")
        text = guide.read_text(encoding="utf-8")
        if EM_DASH in text:
            sys.exit(f"{guide}: has an em-dash")
        files.append((GUIDES / short / "guide.md", guide.read_bytes()))
        outputs = src / "step_outputs.json"
        if outputs.is_file():
            files.append((GUIDES / short / "step_outputs.json", outputs.read_bytes()))
        one_page = src / "guide.html"   # the guide as its own converter wrote it, offered to download
        if one_page.is_file():
            files.append((GUIDES / short / "guide.html", one_page.read_bytes()))
        for rel in sorted(set(IMAGE.findall(text))):
            img = src / rel
            if not img.is_file():
                sys.exit(f"{guide}: picture {rel} not found")
            dest = Path(os.path.normpath(GUIDES / short / rel))
            if GUIDES not in dest.parents:
                sys.exit(f"{guide}: picture {rel} would land outside guides/")
            files.append((dest, img.read_bytes()))
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    args = [a for a in argv[1:] if a != "--check"]
    source = Path(args[0]).resolve() if args else DEFAULT_SOURCE
    if not (source / "scripts" / "build_guide_html.py").is_file():
        sys.exit(f"{source}: not the practicals folder (no scripts/build_guide_html.py)")

    wanted = plan(source)
    keep = {path for path, _ in wanted}
    changed = 0
    for path, data in wanted:
        old = path.read_bytes() if path.is_file() else None
        if old == data:
            continue
        changed += 1
        print(("would write " if check else "wrote ") + str(path.relative_to(ROOT))
              + ("" if old is None else "  (changed)"))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    # a picture the guide no longer uses does not stay behind
    stale = [p for p in GUIDES.rglob("*")
             if p.is_file() and p not in keep and p.name != ".DS_Store"
             and "__pycache__" not in p.parts] if GUIDES.is_dir() else []
    for p in stale:
        changed += 1
        print(("would remove " if check else "removed ") + str(p.relative_to(ROOT)))
        if not check:
            p.unlink()
    total = sum(len(data) for _, data in wanted)
    print(f"{len(wanted)} files, {total / 1e6:.1f} MB, {changed} changed, from {source}")
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
