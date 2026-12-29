#!/usr/bin/env python3
"""Fail when the PDF build has a line, a formula or a table that sticks out of the text block.

LaTeX does not stop on these: it prints `Overfull \\hbox (12.3pt too wide)` in the log and goes on, and the formula or the table
runs into the margin or off the page. The same for a page that does not fit: `Overfull \\vbox (276pt too high) has occurred while
\\output is active` means that a float (a figure) and the text around it could not be laid out, and the text after the float can
be lost from the PDF. This is always an error above the limit. `_quarto.yml` asks Quarto to keep the LaTeX log (`latex-clean: false`), and this script
reads it after `make pdf`. An overflow larger than --max-pt (default 5 pt, a bit less than the outer margin of 54 pt, so
anything smaller is invisible) is an error. The report gives the size, the page, and the start of the offending line.

A second check reads the PDF itself, because a box drawn over the text above it leaves no trace in the log: the title bar of a
"Review Questions" box must start at least MIN_GAP_PT below the last line of text above it. A box that starts too close was drawn over
the end of the box of the answer before it (the last line and the bottom rule are hidden).

Usage: check_pdf_overflow.py [--log index.log] [--pdf _book/The-Embedding-Revolution.pdf] [--max-pt 5] [--list-all]
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OVERFULL = re.compile(r"^Overfull \\hbox \(([\d.]+)pt too wide\)(.*)$")
OVERFULL_V = re.compile(r"^Overfull \\vbox \(([\d.]+)pt too high\) has occurred while \\output is active")
PAGE = re.compile(r"\[(\d+)(?=[\s\]]|$)")  # a page that was shipped out: [53] or [53 (the closing bracket comes lines later)


PDF = ROOT / "_book" / "The-Embedding-Revolution.pdf"
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
MIN_GAP_PT = 6.0  # the gap above the title of a box is 10 pt or more when the box is placed well; -1 pt when it covers the text above


def box_overlaps(bbox_xml: str, min_gap: float = MIN_GAP_PT):
    """Yields (page, gap in pt) for every "Review Questions" title that starts less than `min_gap` below the text above it.

    `bbox_xml` is the output of `pdftotext -bbox`; the gap is measured against the words above the title that share its columns.
    """
    for page, chunk in enumerate(bbox_xml.split("<page ")[1:], 1):
        words = [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in WORD.findall(chunk)]
        for i, w in enumerate(words[:-1]):
            if w[4] != "Review" or words[i + 1][4] != "Questions":
                continue
            gaps = [w[1] - v[3] for v in words if v[1] < w[1] and w[1] - v[1] < 30 and v[0] < w[2] and v[2] > w[0]]
            if gaps and min(gaps) < min_gap:
                yield page, min(gaps)


def find_log() -> Path:
    """The LaTeX log of the last XeLaTeX run of the project (Quarto names it after the first file of the book)."""
    logs = [p for p in ROOT.glob("*.log") if "XeTeX" in p.read_text(errors="replace")[:500]]
    if not logs:
        sys.exit("ERROR: no XeLaTeX log in the project root. Is `latex-clean: false` set for the pdf format in _quarto.yml?")
    return max(logs, key=lambda p: p.stat().st_mtime)


def overflows(log: Path):
    """Yields (size in pt, number of the last page shipped out, where, excerpt) for every overfull hbox of the log."""
    lines = log.read_text(errors="replace").splitlines()
    page, pdf_page, i = 0, 0, 0
    while i < len(lines):
        vertical = OVERFULL_V.match(lines[i])
        if vertical:
            yield float(vertical.group(1)), page, pdf_page, "(a page that does not fit: text can be lost)", ""
            i += 1
            continue
        match = OVERFULL.match(lines[i])
        if match:
            where = match.group(2).strip() or "in a box"
            excerpt = lines[i + 1][:110] if i + 1 < len(lines) else ""
            yield float(match.group(1)), page, pdf_page, where, excerpt
            i += 3  # the line itself, its excerpt and the empty box
            continue
        if not lines[i].startswith(("Missing character", "Underfull", "Overfull")):
            for found in PAGE.findall(lines[i]):
                page, pdf_page = int(found), pdf_page + 1
        i += 1


def missing_characters(log: Path):
    """Yields (character, font) for every glyph that XeLaTeX/LuaLaTeX could not find in the font and left out of the PDF.

    The log only says `Missing character: There is no X (U+....) in font ...`; the build goes on and the symbol is blank in the PDF
    (for example a bold capital Sigma written `\\mathbf{\\Sigma}`, or a Greek letter typed in the text).
    """
    pattern = re.compile(r"^Missing character: There is no (.+?) \((U\+[0-9A-F]+)\) in font (.*?):")
    for line in log.read_text(errors="replace").splitlines():
        match = pattern.match(line)
        if match:
            yield match.group(1), match.group(2), match.group(3)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--log", type=Path, help="LaTeX log (default: the latest *.log of the project root)")
    parser.add_argument("--pdf", type=Path, default=PDF, help="PDF to check for boxes drawn over the text above them")
    parser.add_argument("--max-pt", type=float, default=5.0, help="largest overflow tolerated, in pt (default 5)")
    parser.add_argument("--list-all", action="store_true", help="also list the overflows below the limit")
    args = parser.parse_args()
    log = args.log or find_log()

    glyphs = list(missing_characters(log))
    if glyphs:
        counts = {}
        for char, code, font in glyphs:
            counts[(char, code, font)] = counts.get((char, code, font), 0) + 1
        for (char, code, font), n in counts.items():
            print(f"ERROR: {n}x missing glyph {char} ({code}) in font {font}: it is blank in the PDF", file=sys.stderr)
        print("       Use \\boldsymbol{...} for a bold Greek letter in a formula, and $\\kappa$ for a Greek letter in the text.", file=sys.stderr)

    found = list(overflows(log))
    bad = [f for f in found if f[0] > args.max_pt]
    for size, page, pdf_page, where, excerpt in sorted(found, key=lambda f: -f[0]):
        if size > args.max_pt or args.list_all:
            flag = "ERROR" if size > args.max_pt else "minor"
            direction = "too high" if "does not fit" in where else "too wide"
            print(f"{flag}: {size:.1f}pt {direction}, after page [{page}] (PDF page {pdf_page + 1}) {where}\n         {excerpt}", file=sys.stderr)
    covered = []
    if args.pdf.exists():
        xml = subprocess.run(["pdftotext", "-bbox", str(args.pdf), "-"], capture_output=True, text=True, check=True).stdout
        covered = list(box_overlaps(xml))
        for page, gap in covered:
            print(f"ERROR: the Review Questions box on PDF page {page} starts {gap:.1f}pt below the text above it "
                  f"(at least {MIN_GAP_PT:g}pt expected): it covers the end of the box above", file=sys.stderr)
    if glyphs and not (bad or covered):
        return 1
    if bad or covered:
        if not bad:
            return 1
        print(f"\nERROR: {len(bad)} formula(s), table(s), line(s) or page(s) stick out of the text block by more than {args.max_pt:g}pt "
              f"in {log.name}. Split the formula (aligned), narrow the table (relative column widths in the separator row) "
              f"or rephrase.", file=sys.stderr)
        return 1
    print(f"No overflow above {args.max_pt:g}pt in {log.name} ({len(found)} smaller ones).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
