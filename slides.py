#!/usr/bin/env python3
"""Turn the slides and the notes of the sessions into pictures the site can show.

    python3 slides.py                      every deck that is new or has changed
    python3 slides.py T5                   only the decks of one session
    python3 slides.py --check              say what is missing or old, change nothing
    python3 slides.py T5 --pdf slides.pdf  use this PDF, an export from PowerPoint,
                                           for the PowerPoint file of that session
    python3 slides.py --extra welcome intro.pptx --pdf intro.pdf --leave-out 8 11
                                           a deck that is not in sessions/, see below
    python3 slides.py --extra welcome intro.pptx --pdf intro.pdf --offer
                                           the same, kept with its PDF to download

A trainer puts a PowerPoint file or a PDF in sessions/<ID>/. A browser cannot
show a PowerPoint file, and a PDF inside a page depends on the browser, so this
script draws every slide and every page once, as a picture, into

    slides/<ID>/<name of the file>/001.webp, 002.webp, ...
                                   thumbs.webp   every slide, small, in one picture
                                   deck.json     what it was made from
                                   <name>.pdf    the slides as a PDF, to download, unless
                                                 the PDF is already next to the file

and build.py shows them in the page: slides one at a time, with the keys and a
strip of small ones, and notes as pages to scroll. The pictures are kept in the
repository, so the site builds without PowerPoint, LibreOffice or Poppler.

Where the pages come from, in this order:
  1. the PDF given with --pdf;
  2. a PDF with the same name next to the PowerPoint file;
  3. LibreOffice, which may draw a slide a little differently from PowerPoint.
A PDF is drawn as it is. The original files are only read, never changed.

--extra draws a deck that is not the material of a session and stays out of the
repository, such as the opening of the course: only its pictures are kept, in
slides/<folder>/<name of the file>/, and neither the file nor its PDF. With
--leave-out the slides named are not drawn, and the deck is numbered without
them. With --offer the file and its PDF are kept beside the pictures, and the page
offers them to download: give a copy made for the room, not the trainer's file.
A page of docs/ shows such a deck with
<div class="ob-deck" data-deck="<folder>/<name of the file>"></div>.

Needs Poppler (pdftoppm, pdfinfo, pdftotext) and Pillow.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SESSIONS = ROOT / "sessions"
SLIDES = ROOT / "slides"
PRESENTATIONS = {".pptx", ".ppt", ".odp", ".key"}
SLIDE_WIDTH = 1600      # a slide, wide enough for a projector
PAGE_WIDTH = 1400       # a page of notes, sharp at the width of the column
THUMB_WIDTH = 320
THUMB_COLUMNS = 10


def slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def need(tool: str) -> str:
    found = shutil.which(tool)
    if not found:
        sys.exit(f"slides.py needs {tool}, and it is not installed")
    return found


def decks(only: list[str]) -> list[Path]:
    out = []
    for folder in sorted(SESSIONS.iterdir()):
        if not folder.is_dir() or (only and folder.name not in only):
            continue
        files = sorted(f for f in folder.iterdir()
                       if f.is_file() and f.suffix.lower() in PRESENTATIONS | {".pdf"})
        shown = {f.stem for f in files if f.suffix.lower() in PRESENTATIONS}
        # a PDF with the name of a PowerPoint file is that file, exported: not a deck of its own
        out += [f for f in files if not (f.suffix.lower() == ".pdf" and f.stem in shown)]
    return out


def home(deck: Path) -> Path:
    return SLIDES / deck.parent.name / slug(deck.stem)


def state(deck: Path) -> str:
    meta = home(deck) / "deck.json"
    if not meta.is_file():
        return "missing"
    info = json.loads(meta.read_text(encoding="utf-8"))
    if info.get("md5") != md5(deck):
        return "old"
    if any(not (home(deck) / f"{k:03d}.webp").is_file() for k in range(1, info["n"] + 1)):
        return "incomplete"
    return "ready"


def to_pdf(deck: Path, given: Path | None, work: Path) -> tuple[Path, str]:
    """The pages of a deck as a PDF, and a word on where they came from."""
    if deck.suffix.lower() == ".pdf":
        return deck, "the PDF itself"
    if given:
        return given, "a PDF exported from PowerPoint"
    beside = deck.with_suffix(".pdf")
    if beside.is_file():
        return beside, "the PDF next to the file"
    office = shutil.which("soffice") or shutil.which("libreoffice")
    if not office:
        sys.exit(f"{deck.name}: put its PDF next to it, give one with --pdf, or install LibreOffice")
    subprocess.run([office, "--headless", "--convert-to", "pdf", "--outdir", str(work), str(deck)],
                   check=True, capture_output=True)
    return work / (deck.stem + ".pdf"), "LibreOffice"


def page_size(pdf: Path) -> tuple[int, float, float]:
    text = subprocess.run([need("pdfinfo"), str(pdf)], check=True, capture_output=True, text=True).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", text, re.M).group(1))
    w, h = map(float, re.search(r"^Page size:\s+([\d.]+) x ([\d.]+)", text, re.M).groups())
    return pages, w, h


def lines_of(pdf: Path) -> list[list[list[tuple[str, float]]]]:
    """Every page as its lines, every line as its words, every word with its height."""
    read = subprocess.run([need("pdftotext"), "-bbox-layout", str(pdf), "-"], capture_output=True, text=True)
    if read.returncode == 0:
        raw = re.sub(r'\sxmlns="[^"]+"', "", read.stdout, count=1)
        return [[[(w.text or "", float(w.get("yMax")) - float(w.get("yMin"))) for w in line.iter("word")]
                 for line in page.iter("line")]
                for page in ET.fromstring(raw).iter("page")]
    # pdftotext -bbox-layout stops on a PDF whose title is empty, as PowerPoint can write it;
    # -tsv gives the same words and lines without the title
    raw = subprocess.run([need("pdftotext"), "-tsv", str(pdf), "-"],
                         check=True, capture_output=True, text=True).stdout
    pages = []
    for row in raw.splitlines()[1:]:
        cells = row.split("\t", 11)
        level, height, text = cells[0], float(cells[9]), cells[11] if len(cells) > 11 else ""
        if level == "1":
            pages.append([])
        elif level == "4":
            pages[-1].append([])
        elif level == "5":
            pages[-1][-1].append((text, height))
    return pages


def words_of(pdf: Path, pages: int) -> tuple[list[str], list[str]]:
    """For every page, its heading (the line set largest) and all of its words."""
    titles, texts = [], []
    for page in lines_of(pdf):
        best, lines = (0.0, ""), []
        for words in page:
            said = " ".join(t for t, _ in words).strip()
            if not said:
                continue
            lines.append(said)
            size = max(h for _, h in words)
            if len(said) >= 6 and size > best[0] * 1.08:
                best = (size, said)
        titles.append(best[1])
        texts.append(" ".join(lines))
    assert len(titles) == pages, (len(titles), pages)
    return titles, texts


def render(deck: Path, given: Path | None, out: Path | None = None, leave_out: frozenset = frozenset(),
           offer: bool = False) -> dict:
    """Draw a deck. With out it is an extra deck: drawn there, and only its pictures kept,
    unless offer keeps the file and its PDF too."""
    from PIL import Image

    extra = out is not None
    out = out or home(deck)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        pdf, how = to_pdf(deck, given, work)
        pages, w, h = page_size(pdf)
        kind = "slides" if w > h else "pages"
        width = SLIDE_WIDTH if kind == "slides" else PAGE_WIDTH
        subprocess.run([need("pdftoppm"), "-png", "-scale-to-x", str(width), "-scale-to-y", "-1",
                        str(pdf), str(work / "p")], check=True, capture_output=True)
        shots = sorted(work.glob("p-*.png"))
        if len(shots) != pages:
            sys.exit(f"{deck.name}: {pages} pages in the PDF and {len(shots)} pictures drawn")
        titles, texts = words_of(pdf, pages)
        if leave_out - set(range(1, pages + 1)):
            sys.exit(f"{deck.name}: it has {pages} slides, and --leave-out names one it does not have")
        kept = [k for k in range(1, pages + 1) if k not in leave_out]
        shots, titles, texts = ([shots[k - 1] for k in kept], [titles[k - 1] for k in kept],
                                [texts[k - 1] for k in kept])

        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        size, thumbs = None, []
        for k, shot in enumerate(shots, 1):
            with Image.open(shot) as im:
                im = im.convert("RGB")
                size = size or im.size
                im.save(out / f"{k:03d}.webp", "WEBP", quality=84 if kind == "slides" else 80, method=6)
                if kind == "slides":
                    thumbs.append(im.resize((THUMB_WIDTH, round(THUMB_WIDTH * im.height / im.width)),
                                            Image.LANCZOS))
        info = {"source": deck.name, "md5": md5(deck), "kind": kind, "n": len(kept),
                "width": size[0], "height": size[1], "made_from": how}
        if extra:
            info["extra"] = True
        if leave_out:
            info.update(of=pages, left_out=sorted(leave_out))
        if thumbs:
            tw, th = thumbs[0].size
            rows = -(-len(thumbs) // THUMB_COLUMNS)
            sheet = Image.new("RGB", (tw * THUMB_COLUMNS, th * rows), "white")
            for i, t in enumerate(thumbs):
                sheet.paste(t, ((i % THUMB_COLUMNS) * tw, (i // THUMB_COLUMNS) * th))
            sheet.save(out / "thumbs.webp", "WEBP", quality=72, method=6)
            info.update(columns=THUMB_COLUMNS, rows=rows, titles=titles)
        # the PDF of a PowerPoint file is offered beside it; one that sits in sessions/ already is not copied
        if deck.suffix.lower() != ".pdf" and not extra and pdf != deck.with_suffix(".pdf"):
            shutil.copyfile(pdf, out / (slug(deck.stem) + ".pdf"))
            info["pdf"] = slug(deck.stem) + ".pdf"
        if offer:   # an extra deck offered to download: the file and its PDF, beside the pictures
            shutil.copyfile(deck, out / deck.name)
            info["file"] = deck.name
            if deck.suffix.lower() != ".pdf":
                shutil.copyfile(pdf, out / (slug(deck.stem) + ".pdf"))
                info["pdf"] = slug(deck.stem) + ".pdf"
        info["text"] = texts
        (out / "deck.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sessions", nargs="*", help="codes of sessions, such as T5; none means all")
    ap.add_argument("--check", action="store_true", help="say what is missing or old, change nothing")
    ap.add_argument("--pdf", type=Path, help="a PDF of the PowerPoint file of the one session given")
    ap.add_argument("--again", action="store_true", help="draw again what is already there")
    ap.add_argument("--extra", nargs=2, metavar=("FOLDER", "FILE"),
                    help="draw a deck that is not in sessions/ into slides/FOLDER/, pictures only")
    ap.add_argument("--leave-out", type=int, nargs="+", default=[], metavar="N",
                    help="with --extra: the slides that are not to be shown")
    ap.add_argument("--offer", action="store_true",
                    help="with --extra: keep the file and its PDF, and offer them to download")
    args = ap.parse_args()

    if args.extra:
        folder, deck = args.extra[0], Path(args.extra[1])
        if not deck.is_file():
            sys.exit(f"no such file: {deck}")
        if not re.fullmatch(r"[a-z0-9-]+", folder) or (SESSIONS / folder.upper()).is_dir():
            sys.exit("--extra: the folder is a short name in small letters that is not a session, such as welcome")
        out = SLIDES / folder / slug(deck.stem)
        if args.offer and args.leave_out:
            sys.exit("--offer gives the file as it is: make a copy without those slides instead of --leave-out")
        info = render(deck, args.pdf, out=out, leave_out=frozenset(args.leave_out), offer=args.offer)
        weight = sum(f.stat().st_size for f in out.iterdir()) / 1e6
        left = f", without {', '.join(map(str, info['left_out']))}" if info.get("left_out") else ""
        print(f"  drawn       {out.relative_to(ROOT).as_posix()}: {info['n']} slides{left} "
              f"from {info['made_from']}, {weight:.1f} MB")
        return 0
    if args.leave_out or args.offer:
        sys.exit("--leave-out and --offer go with --extra")

    found = decks(args.sessions)
    if args.pdf:
        shown = [d for d in found if d.suffix.lower() in PRESENTATIONS]
        if len(args.sessions) != 1 or len(shown) != 1:
            sys.exit("--pdf goes with one session that has one PowerPoint file")
        if not args.pdf.is_file():
            sys.exit(f"no such file: {args.pdf}")

    todo = 0
    for deck in found:
        now = state(deck)
        name = deck.relative_to(ROOT).as_posix()
        mine = args.pdf if args.pdf and deck.suffix.lower() in PRESENTATIONS else None
        if now == "ready" and not args.again and not mine:
            print(f"  ready       {name}")
            continue
        todo += 1
        if args.check:
            print(f"  {now:<11} {name}")
            continue
        info = render(deck, mine)
        what = "slides" if info["kind"] == "slides" else "pages"
        weight = sum(f.stat().st_size for f in home(deck).iterdir()) / 1e6
        print(f"  drawn       {name}: {info['n']} {what} from {info['made_from']}, {weight:.1f} MB")
    for left in sorted(p for p in SLIDES.glob("*/*") if p.is_dir()) if SLIDES.is_dir() else []:
        meta = left / "deck.json"
        if meta.is_file() and json.loads(meta.read_text(encoding="utf-8")).get("extra"):
            continue   # an extra deck: no file under sessions/ to look for
        if not args.sessions and left not in {home(d) for d in found}:
            print(f"  no file     {left.relative_to(ROOT).as_posix()}: the file it was drawn from is gone")
    if args.check and todo:
        print(f"{todo} to draw: python3 slides.py")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
