#!/usr/bin/env python3
"""Mine real consistency fixes from git history (Set A of the consistency eval).

Idea: a commit that renames a term, symbol or number in several files is a consistency fix.
Before the commit the book was inconsistent with the NEW wording; the other files still carried
the OLD wording. So, for each such edit:

  claim   = the new text written in file F1 (what an author would be adding now)
  gold    = the old passages in OTHER files of the parent tree that the same commit had to rewrite
            to match (they conflict with the claim until fixed)
  corpus  = the parent tree, with F1 excluded (a passage must not match itself)

Detection is mechanical: a hunk is a "small edit" if the words removed and the words added are
few; a commit qualifies when the same (removed-words, added-words) pair occurs in >= 2 files.

Output: candidates.jsonl (one case per line, before curation). Run from anywhere in the repo.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PATHSPEC = ["chapters", "parts", "notes", "index.qmd", "README.md", "code"]
EXTS = (".qmd", ".md", ".py")
MAX_SMALL = 4  # max distinct words removed / added for an edit to count as a small, rename-like edit


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def words(s: str) -> list[str]:
    return re.findall(r"\w+", s.lower())


def parse_diff(commit: str) -> list[dict]:
    """Hunks (-U0) of one commit vs its first parent: {path, old_start, old_lines, removed[], added[]}."""
    out = git("diff", "-U0", "--no-color", f"{commit}^", commit, "--", *PATHSPEC)
    hunks: list[dict] = []
    path = None
    cur = None
    for ln in out.split("\n"):
        if ln.startswith("+++ b/"):
            path = ln[6:]
        elif ln.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", ln)
            cur = {
                "path": path,
                "old_start": int(m.group(1)),
                "old_len": int(m.group(2)) if m.group(2) is not None else 1,
                "new_start": int(m.group(3)),
                "removed": [],
                "added": [],
            }
            hunks.append(cur)
        elif cur is not None and ln.startswith("-") and not ln.startswith("---"):
            cur["removed"].append(ln[1:])
        elif cur is not None and ln.startswith("+") and not ln.startswith("+++"):
            cur["added"].append(ln[1:])
    return [h for h in hunks if h["path"] and h["path"].endswith(EXTS)]


def small_edit_key(h: dict) -> tuple[frozenset, frozenset] | None:
    if not h["removed"] or not h["added"]:
        return None
    ro, ad = collections.Counter(words(" ".join(h["removed"]))), collections.Counter(words(" ".join(h["added"])))
    gone = frozenset((ro - ad).keys())
    new = frozenset((ad - ro).keys())
    if not gone or not new or len(gone) > MAX_SMALL or len(new) > MAX_SMALL:
        return None
    return gone, new


def mine(commits: list[str], min_files: int = 2, min_chars: int = 80) -> list[dict]:
    cases: list[dict] = []
    for c in commits:
        try:
            hunks = parse_diff(c)
        except subprocess.CalledProcessError:
            continue  # root commit
        groups: dict[tuple, list[dict]] = collections.defaultdict(list)
        for h in hunks:
            k = small_edit_key(h)
            if k and len(" ".join(h["added"])) >= min_chars and len(" ".join(h["removed"])) >= min_chars:
                groups[k].append(h)
        for (gone, new), hs in groups.items():
            files = {h["path"] for h in hs}
            if len(files) < min_files:
                continue
            for h in hs:
                gold = [
                    {"path": g["path"], "line_start": g["old_start"], "line_end": g["old_start"] + max(g["old_len"], 1) - 1,
                     "old_text": " ".join(g["removed"])}
                    for g in hs if g["path"] != h["path"]
                ]
                cases.append(
                    {
                        "source": "history",
                        "commit": c,
                        "parent": git("rev-parse", f"{c}^").strip(),
                        "claim": " ".join(h["added"]).strip(),
                        "claim_path": h["path"],
                        "old_words": sorted(gone),
                        "new_words": sorted(new),
                        "gold": gold,
                    }
                )
    return cases


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=None, help="git date, e.g. 2026-10-01")
    ap.add_argument("--out", type=Path, default=Path(__file__).with_name("candidates.jsonl"))
    a = ap.parse_args()
    args = ["rev-list", "--no-merges", "HEAD"] + ([f"--since={a.since}"] if a.since else [])
    commits = git(*args).split()
    cases = mine(commits)
    with a.out.open("w") as f:
        for i, c in enumerate(cases):
            c["id"] = f"hist-{i:03d}"
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    by_commit = collections.Counter(c["commit"][:7] for c in cases)
    print(f"{len(commits)} commits scanned, {len(cases)} candidate cases from {len(by_commit)} commits")
    print(by_commit.most_common(15))
    return 0


if __name__ == "__main__":
    sys.exit(main())
