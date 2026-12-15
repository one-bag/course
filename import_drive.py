#!/usr/bin/env python3
"""Bring what the trainers have put in the shared Drive folder into sessions/.

    python3 import_drive.py ~/Downloads/Presentaciones.zip
    python3 import_drive.py /path/to/Presentaciones        the same folder, unzipped
    python3 import_drive.py --check Presentaciones.zip      change nothing, say what would change

In the Drive folder every session has a folder, and its name carries the code of
the session: T1 to T8 for the talks, P1 to P8 for the practicals, as in
"20261214-11_15_P1_Victor-Carlos". From each of those folders this script copies
into sessions/T1 ... sessions/P8:

  * every Markdown file, which becomes the guide or the notes of the session,
  * every picture and every file that a Markdown file links to,
  * every slide deck and document: .pptx .pdf .key .odp
  * every page made to be read in a browser: .html

Everything else in a session folder stays behind (results of a tool, scratch
files) and is listed, so nothing goes on the site by accident. A folder with no
session code, and the files at the top of the Drive folder, are never copied:
they are listed for somebody to decide by hand.

A file that matches a line of "hold" in site.toml ([drive]) is not copied
either, and is listed as held back: this repository is public, so whatever is
in it can be read before its session. A file that matches a line of "keep" is
not copied over the one in sessions/, which was corrected on GitHub; when the
two differ, it is listed, to be compared by hand.

Nothing in sessions/ is deleted. A file that is in sessions/ and no longer in
the Drive folder is listed, and stays until somebody removes it.

Then build the site: python3 build.py --all
"""

from __future__ import annotations

import fnmatch
import re
import shutil
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
SESSIONS = ROOT / "sessions"

CODE = re.compile(r"(?<![A-Za-z0-9])([TP])([1-8])(?![A-Za-z0-9])")
DECKS = {".pptx", ".pdf", ".key", ".odp", ".html"}


def drive_patterns(key: str) -> list[str]:
    """The lines of "hold" or "keep" in site.toml ([drive])."""
    with open(ROOT / "site.toml", "rb") as fh:
        return tomllib.load(fh).get("drive", {}).get(key, [])


def is_held(name: str, patterns: list[str]) -> bool:
    """name is SESSION/path, such as P6/P6_guide.html."""
    return any(fnmatch.fnmatchcase(name, p) for p in patterns)
# [text](target) and ![alt](target), with the target bare, <in angle brackets> or with a "title"
MD_TARGET = re.compile(r"\]\(\s*(?:<([^>]+)>|([^)\s]+))(?:\s+\"[^\"]*\")?\s*\)")
HTML_TARGET = re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']""")
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini"}


def unpack(archive: Path, into: Path) -> None:
    """Unzip, refusing any name that would land outside the folder."""
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            name = info.filename
            if name.startswith(("/", "\\")) or ".." in Path(name).parts:
                sys.exit(f"{archive.name}: refuses to unpack {name!r}")
        z.extractall(into)


def session_folders(top: Path) -> tuple[dict[str, Path], list[Path], list[Path]]:
    """The folder of each session, the folders with no code, and the loose files."""
    # the zip of a Drive folder holds one folder, with everything inside it
    while True:
        kids = [k for k in top.iterdir() if k.name not in JUNK and not k.name.startswith("__MACOSX")]
        if len(kids) == 1 and kids[0].is_dir() and not CODE.search(kids[0].name):
            top = kids[0]
        else:
            break
    found: dict[str, Path] = {}
    other, loose = [], []
    for k in sorted(kids):
        if k.is_file():
            loose.append(k)
            continue
        m = CODE.search(k.name)
        if not m:
            other.append(k)
            continue
        code = m.group(1) + m.group(2)
        if code in found:
            sys.exit(f"two folders for {code}: {found[code].name} and {k.name}")
        found[code] = k
    return found, other, loose


def linked_files(md: Path, folder: Path) -> list[Path]:
    """The files inside the session folder that this Markdown file shows or links to."""
    text = md.read_text(encoding="utf-8", errors="replace")
    targets = [a or b for a, b in MD_TARGET.findall(text)] + HTML_TARGET.findall(text)
    out = []
    for t in targets:
        t = t.split("#")[0].split("?")[0]
        if not t or re.match(r"^[a-z][a-z0-9+.-]*:", t) or t.startswith("//"):
            continue
        for candidate in (t, unquote(t)):
            f = (md.parent / candidate).resolve()
            if f.is_file() and folder.resolve() in f.parents and f.suffix.lower() != ".md":
                out.append(f)
                break
    return out


def beside(page: Path) -> list[Path]:
    """The files under an HTML file's folder that it loads or links to, such as its script."""
    text = page.read_text(encoding="utf-8", errors="replace")
    out = []
    for t in HTML_TARGET.findall(text):
        t = t.split("#")[0].split("?")[0]
        if not t or re.match(r"^[a-z][a-z0-9+.-]*:", t) or t.startswith("/"):
            continue
        f = (page.parent / unquote(t)).resolve()
        if f.is_file() and page.parent.resolve() in f.parents and f.suffix.lower() != ".md":
            out.append(f)
    return out


def plan(folder: Path) -> tuple[list[Path], list[Path]]:
    """What to copy from one session folder, and what stays behind."""
    files = [f for f in sorted(folder.rglob("*")) if f.is_file() and f.name not in JUNK]
    take: set[Path] = set()
    for f in files:
        if f.suffix.lower() == ".md":
            take.add(f.resolve())
            for linked in linked_files(f, folder):
                take.add(linked)
                if linked.suffix.lower() in (".html", ".htm"):
                    # a report made by a tool loads its script and pictures from beside it
                    take.update(beside(linked))
        elif f.suffix.lower() in DECKS:
            take.add(f.resolve())
    keep = [f for f in files if f.resolve() in take]
    leave = [f for f in files if f.resolve() not in take]
    return keep, leave


def main(argv: list[str]) -> int:
    check = "--check" in argv
    args = [a for a in argv[1:] if a != "--check"]
    if len(args) != 1:
        sys.exit(__doc__.split("\n\n")[1])
    source = Path(args[0]).expanduser().resolve()
    if not source.exists():
        sys.exit(f"{source}: not found")

    with tempfile.TemporaryDirectory() as tmp:
        if source.is_file():
            unpack(source, Path(tmp))
            top = Path(tmp)
        else:
            top = source
        found, other, loose = session_folders(top)
        if not found:
            sys.exit(f"{source}: no folder named after a session (T1 to T8, P1 to P8)")

        changed = 0
        hold, ours = drive_patterns("hold"), drive_patterns("keep")
        for code in sorted(found, key=lambda c: (int(c[1]), c[0] == "P")):
            folder = found[code]
            keep, leave = plan(folder)
            dest = SESSIONS / code
            seen = set()
            for f in keep:
                rel = f.relative_to(folder)
                seen.add(rel.as_posix())
                target = dest / rel
                if is_held(f"{code}/{rel.as_posix()}", hold):
                    print(f"held back   {code}/{rel.as_posix()}  (hold in site.toml)"
                          + ("  REMOVE the copy in sessions/" if target.is_file() else ""))
                    continue
                if is_held(f"{code}/{rel.as_posix()}", ours) and target.is_file():
                    if target.read_bytes() != f.read_bytes():
                        print(f"kept        sessions/{code}/{rel.as_posix()}  (keep in site.toml; "
                              "the shared folder has another version: compare by hand)")
                    continue
                if target.is_file() and target.read_bytes() == f.read_bytes():
                    continue
                changed += 1
                print(f"{'would copy' if check else 'copied'}  sessions/{code}/{rel.as_posix()}"
                      + ("  (changed)" if target.is_file() else ""))
                if not check:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, target)
            if not keep:
                print(f"empty       {code}: {folder.name}")
            if leave:
                kinds = sorted({f.suffix.lower() or "(no ending)" for f in leave})
                print(f"left behind {code}: {len(leave)} files that no page shows ({', '.join(kinds)})")
            if dest.is_dir():
                for old in sorted(p for p in dest.rglob("*") if p.is_file() and p.name not in JUNK):
                    if old.relative_to(dest).as_posix() not in seen and old.name != "README.md":
                        print(f"only here   sessions/{code}/{old.relative_to(dest).as_posix()}  (not in the Drive folder)")
        for k in other:
            n = sum(1 for f in k.rglob("*") if f.is_file() and f.name not in JUNK)
            print(f"not copied  {k.name}/  ({n} files, no session code in its name)")
        for f in loose:
            print(f"not copied  {f.name}  (at the top of the Drive folder)")
        print(f"{len(found)} session folders read, {changed} files "
              + ("would change" if check else "copied or updated"))
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
