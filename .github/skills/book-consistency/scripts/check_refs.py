#!/usr/bin/env python3
"""Mechanical consistency checks that need no retrieval and no model.

Born from the consistency eval: renames of chapters, labels and question numbers were the classes
that text retrieval could not find (the claim holds the new name, the stale passage the old one),
and a lookup does find them exactly. Complements validate_book.py, which deliberately skips Quarto
cross-reference keys (they resolve against labels, not references.bib) and never checks that they do.

Checks (each finding is an error; exit status 1 if any):
  1. unresolved-ref   an @sec-/@fig-/@tbl-/@eq-/... key or a (#label) link with no {#label} anywhere in the book
  2. duplicate-label  the same {#label} defined twice
  3. dead-chapter     a `chapters/<stem>.qmd` path, or a @sec-ch-<stem> key, naming a chapter that does not exist
  4. question-gap     the numbered ids of a chapter's questions (q-<name>-N) are not 1..n
Fenced code, inline code and HTML comments are ignored. Notes are checked for (3) only when listed in NOTE_FILES
(notes keep history, so old names there are often deliberate).

Usage: check_refs.py [--root DIR]
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

REPO = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
BOOK_GLOBS = ["index.qmd", "parts/*.qmd", "chapters/*.qmd"]
NOTE_FILES = ["notes/question_tree.md"]  # notes that must track the current chapters
GENERATED = {"chapters/solutions.qmd"}  # copies of other chapters' blocks: used for references, not for labels
XREF_PREFIX = r"(?:sec|fig|tbl|eq|lst|thm|lem|cor|prp|cnj|def|exm|exr|q)"

LABEL_RE = re.compile(r"\{[^}\n]*?#([A-Za-z][\w:-]*)")
KEY_RE = re.compile(rf"(?<![\w@])@({XREF_PREFIX}-[\w:-]*\w)")
LINK_RE = re.compile(r"\]\(#([A-Za-z][\w:-]*)\)")
CHAPTER_PATH_RE = re.compile(r"\bchapters/([A-Za-z0-9_]+)\.qmd")
CH_KEY_RE = re.compile(r"@sec-ch-([a-z0-9-]+)")
QUESTION_RE = re.compile(r"^q-([a-z0-9-]+?)-(\d+)$")


def strip_non_prose(text: str) -> str:
    """Blank out fenced code, inline code and HTML comments, keeping line numbers."""
    def blank(m: re.Match) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"^```.*?^```", blank, text, flags=re.S | re.M)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    return re.sub(r"`[^`\n]*`", blank, text)


def generated_ids(stem: str, text: str) -> set[str]:
    """filters/book-questions.lua numbers the items of every `::: {.questions}` block of a chapter
    cumulatively and gives each the ids q-<stem>-<i> and sol-<stem>-<i>; they are never written in the file."""
    n, in_block = 0, False
    for ln in text.split("\n"):
        if re.match(r"^:::+\s*\{[^}]*\.questions\b", ln):
            in_block = True
        elif in_block and re.match(r"^:::+\s*$", ln):
            in_block = False
        elif in_block and re.match(r"^\d+\.\s", ln):
            n += 1
    return {f"{pre}-{stem}-{i}" for i in range(1, n + 1) for pre in ("q", "sol")}


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def check(root: Path) -> list[str]:
    files = {p.relative_to(root).as_posix(): strip_non_prose(p.read_text(encoding="utf-8"))
             for g in BOOK_GLOBS for p in sorted(root.glob(g))}
    findings: list[str] = []

    # 2. labels (and 4. question ids)
    defined: dict[str, list[str]] = collections.defaultdict(list)
    for rel, text in files.items():
        if rel in GENERATED:
            continue
        for m in LABEL_RE.finditer(text):
            defined[m.group(1)].append(f"{rel}:{line_of(text, m.start())}")
    made = set().union(*(generated_ids(Path(r).stem, t) for r, t in files.items() if r.startswith("chapters/")), set())
    for label, where in sorted(defined.items()):
        if len(where) > 1:
            findings.append(f"duplicate-label  #{label} defined {len(where)} times: {', '.join(where)}")

    # 1. references
    for rel, text in files.items():
        for rx, kind in ((KEY_RE, "@"), (LINK_RE, "#")):
            for m in rx.finditer(text):
                key = m.group(1)
                if key not in defined and key not in made:
                    findings.append(f"unresolved-ref {rel}:{line_of(text, m.start())} {kind}{key}")

    # 3. dead chapter names
    stems = {Path(r).stem for r in files if r.startswith("chapters/")}
    scan = dict(files)
    for note in NOTE_FILES:
        p = root / note
        if p.is_file():
            scan[note] = strip_non_prose(p.read_text(encoding="utf-8"))
    for rel, text in scan.items():
        for m in CHAPTER_PATH_RE.finditer(text):
            if m.group(1) not in stems:
                findings.append(f"dead-chapter    {rel}:{line_of(text, m.start())} chapters/{m.group(1)}.qmd does not exist")
        for m in CH_KEY_RE.finditer(text):
            if f"sec-ch-{m.group(1)}" not in defined:
                findings.append(f"dead-chapter    {rel}:{line_of(text, m.start())} @sec-ch-{m.group(1)} has no chapter")

    # 4. question numbering
    nums: dict[str, list[int]] = collections.defaultdict(list)
    for label in defined:
        m = QUESTION_RE.match(label)
        if m:
            nums[m.group(1)].append(int(m.group(2)))
    for name, ns in sorted(nums.items()):
        if sorted(ns) != list(range(1, len(ns) + 1)):
            findings.append(f"question-gap    q-{name}-N has ids {sorted(ns)}, expected 1..{len(ns)}")
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=REPO)
    a = ap.parse_args()
    findings = check(a.root)
    for f in findings:
        print(f)
    print(f"check_refs: {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
