#!/usr/bin/env python3
"""The two tables of strains, as the room may see them.

    python3 strains.py Presentaciones.zip        # the zip of the shared folder
    python3 strains.py path/to/Presentaciones    # or the folder itself
    python3 strains.py Presentaciones.zip --check   # say what would change, write nothing

The shared folder holds two workbooks with one row for each strain of the course:
ONE-BAG_tuberculosis_strains.xlsx and ONE-BAG_efaecium_strains.xlsx. They are written
for the trainers, so they also say what the room has to find out during the week.
This script copies to data/ only the columns named below, and nothing else: a column
that is not on these lists never reaches the site. Where a strain was isolated is
not on them: strains from one place are easy to put together. The workbooks
themselves stay out of this repository.

For each organism it writes a .tsv, which build.py reads to draw the table of the
page "The data", and an .xlsx with the same rows to download.

It needs openpyxl (pip install openpyxl). The site itself builds without it.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data"

# The columns the room may see, in the order they are written: name in the
# workbook, name in the table of the site.
TUBERCULOSIS = [("strain", "strain"), ("students", "set"), ("lineage", "lineage"),
                ("sublineage", "sublineage"), ("host", "host"),
                ("year", "year"), ("run", "run"), ("layout", "layout")]
EFAECIUM = [("id", "id"), ("strain", "strain"), ("clade", "clade"), ("ST", "ST"), ("host", "host"),
            ("isolation_source", "isolation_source"),
            ("year", "year"), ("run", "run"), ("layout", "layout"), ("platform", "platform"),
            ("reads", "reads"), ("raw_depth", "raw_depth"),
            ("assembly_accession", "assembly_accession"), ("assembly_contigs", "assembly_contigs"),
            ("assembly_length_bp", "assembly_length_bp"), ("biosample", "biosample"),
            ("bioproject", "bioproject"), ("reads_note", "reads_note")]
WHOLE = {"year", "ST", "reads", "assembly_contigs", "assembly_length_bp"}   # written without decimals
SETS = {"case": "case to investigate", "reference": "reference strain"}

# A last look at what is about to be written: none of these words belongs in a
# table for the room. If one turns up, a column has changed its meaning.
NOT_FOR_THE_ROOM = re.compile(r"outbreak|transmi|\bchain|\bclon|sporadic|cluster|\bpairs?\b|identical", re.I)

READ_ME = {
    "tuberculosis": [
        "The tuberculosis sequences of the ONE-BAG 2026 course",
        "One row for each strain. The column set says what each one is: a case to investigate or a "
        "reference strain of known lineage.",
        "Lineage and sublineage are given for the reference strains only. What the cases are is for "
        "you to find out during the week.",
        "Run is the accession of the reads at the European Nucleotide Archive or the Sequence Read "
        "Archive. Layout is PE for paired-end reads and SE for single-end reads.",
    ],
    "efaecium": [
        "The Enterococcus faecium sequences of the ONE-BAG 2026 course",
        "One row for each strain. Every strain has a complete assembly, with its chromosome and its "
        "plasmids, and Illumina paired-end reads.",
        "Clade and ST are the clade and the sequence type of the strain. Raw depth is the bases "
        "deposited over the length of the complete assembly.",
        "Efm17 (E243): its two runs hold the same reads. Use SRR7211773 only; see the column reads_note.",
    ],
}


def workbook_bytes(source: Path, name: str) -> bytes:
    """A workbook from the top of the shared folder, zipped or not."""
    if source.is_dir():
        found = [f for f in source.rglob(name) if len(f.relative_to(source).parts) <= 2]
        if not found:
            sys.exit(f"{source}: no {name} at the top of the folder")
        return found[0].read_bytes()
    with zipfile.ZipFile(source) as z:
        found = [n for n in z.namelist() if n.rsplit("/", 1)[-1] == name and n.count("/") <= 1]
        if not found:
            sys.exit(f"{source}: no {name} at the top of the shared folder")
        return z.read(found[0])


def rows_of(data: bytes, sheet: str) -> list[dict]:
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = wb[sheet]
    table = [r for r in ws.iter_rows(values_only=True) if any(v is not None for v in r)]
    head = [str(h) for h in table[0]]
    return [dict(zip(head, r)) for r in table[1:]]


def cell(key: str, value) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return str(int(value)) if key in WHOLE else str(value)
    return " ".join(str(value).split())


def keep(rows: list[dict], columns: list[tuple[str, str]], what: str) -> list[dict]:
    missing = [old for old, _ in columns if old not in rows[0]]
    if missing:
        sys.exit(f"{what}: the workbook has no column {', '.join(missing)}")
    return [{new: cell(new, r[old]) for old, new in columns} for r in rows]


def natural(text: str) -> list:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", text)]


def tuberculosis(rows: list[dict]) -> list[dict]:
    out = keep(rows, TUBERCULOSIS, "tuberculosis")
    for r in out:
        if r["set"] not in SETS:
            sys.exit(f"tuberculosis: {r['strain']} is neither a case nor a reference in the column students")
        r["set"] = SETS[r["set"]]
        if r["set"] != SETS["reference"]:                       # the lineage of a case is for the room to find
            r["lineage"] = r["sublineage"] = ""
    # the cases by name, then the reference strains by lineage: no other order
    cases = sorted((r for r in out if r["set"] == SETS["case"]), key=lambda r: natural(r["strain"]))
    refs = sorted((r for r in out if r["set"] == SETS["reference"]),
                  key=lambda r: (r["lineage"][:1] != "L", natural(r["lineage"]), natural(r["strain"])))
    return cases + refs


def efaecium(rows: list[dict]) -> list[dict]:
    return sorted(keep(rows, EFAECIUM, "E. faecium"), key=lambda r: natural(r["id"]))


def tsv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def xlsx(rows: list[dict], read_me: list[str]) -> bytes:
    import openpyxl
    from openpyxl.styles import Alignment, Font
    wb = openpyxl.Workbook()
    wb.properties.creator = "ONE-BAG 2026"
    ws = wb.active
    ws.title = "Strains"
    head = list(rows[0])
    ws.append(head)
    for r in rows:
        ws.append([int(v) if k in WHOLE and v.isdigit() else (float(v) if k == "raw_depth" and v else v)
                   for k, v in r.items()])
    for c in ws[1]:
        c.font = Font(bold=True)
    for i, k in enumerate(head, 1):
        width = max(len(k), *(len(r[k]) for r in rows)) + 2
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = min(width, 48)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    note = wb.create_sheet("Read me")
    for line in read_me:
        note.append([line])
    note.column_dimensions["A"].width = 110
    for row in note.iter_rows():
        row[0].alignment = Alignment(wrap_text=True, vertical="top")
    note["A1"].font = Font(bold=True)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source", type=Path, help="the zip of the shared folder, or the folder")
    ap.add_argument("--check", action="store_true", help="say what would change and write nothing")
    args = ap.parse_args()
    if not args.source.exists():
        sys.exit(f"{args.source}: not there")
    tables = {
        "tuberculosis": tuberculosis(rows_of(workbook_bytes(args.source, "ONE-BAG_tuberculosis_strains.xlsx"), "Strains")),
        "efaecium": efaecium(rows_of(workbook_bytes(args.source, "ONE-BAG_efaecium_strains.xlsx"), "Strains")),
    }
    changed = 0
    for name, rows in tables.items():
        text = tsv(rows)
        found = NOT_FOR_THE_ROOM.search(text)
        if found:
            sys.exit(f"{name}: the table for the room would say '{found.group(0)}'. Nothing written.")
        dest = OUT / f"ONE-BAG_{name}_strains.tsv"
        same = dest.is_file() and dest.read_text(encoding="utf-8") == text
        print(f"{name}: {len(rows)} strains, {len(rows[0])} columns, {'no change' if same else 'changed'}")
        if same or args.check:
            changed += not same
            continue
        OUT.mkdir(exist_ok=True)
        dest.write_text(text, encoding="utf-8")
        dest.with_suffix(".xlsx").write_bytes(xlsx(rows, READ_ME[name]))
        changed += 1
    if args.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
