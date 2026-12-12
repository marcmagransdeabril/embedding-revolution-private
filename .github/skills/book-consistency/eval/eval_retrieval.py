#!/usr/bin/env python3
"""Retrieval-only evaluation of the book-consistency index (no LLM involved).

For each case the claim is used as the query against the frozen tree it was labelled on
(Set A: parent of the fixing commit; Set B: SNAPSHOT), with the claim's own file excluded.
A hit is a returned chunk that overlaps a gold passage (Set A: same path and line overlap;
Set B: same path and the chunk contains the gold quote). Reported per set / layer / type:
recall@1,3,5 for cases that have gold, and the top-1 BM25 score for cases that do not
(to see whether a score floor could separate unrelated claims from conflicts).

This measures the retrieval stage only. It says nothing about whether a model then judges
the retrieved passages correctly, and it is valid only for the trees the cases were labelled on.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "scripts"))
import book_index as bi  # noqa: E402

TREES = ROOT / "tmp" / "eval-trees"
PATHS = ["chapters", "parts", "notes", "index.qmd", "README.md", "code", ".github/skills"]
KS = (1, 3, 5)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def tree_for(commit: str) -> tuple[Path, Path]:
    short = commit[:10]
    d, db = TREES / short, TREES / f"{short}.sqlite"
    if not d.exists():
        d.mkdir(parents=True)
        present = [p for p in PATHS if subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{commit}:{p}"],
                                                       capture_output=True).returncode == 0]
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", commit, "--", *present], capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", str(d)], input=tar.stdout, check=True)
        bi.refresh(d, db)
    return d, db


def is_hit(case: dict, h: dict) -> bool:
    for g in case["gold"]:
        if h["path"] != g["path"]:
            continue
        if "quote" in g:
            if norm(g["quote"]) in norm(h["text"]):
                return True
        elif h["line_start"] <= g["line_end"] and g["line_start"] <= h["line_end"]:
            return True
    return False


def load_cases() -> list[dict]:
    cases = []
    snap = (HERE / "SNAPSHOT").read_text().strip()
    for f in sorted(HERE.glob("set_a_*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                c["tree"], c["layer"] = c["parent"], "history/" + c["type"]
                cases.append(c)
    for f in sorted(HERE.glob("set_b_*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                c["tree"] = snap
                c.setdefault("type", c.get("conflict_type"))
                cases.append(c)
    return cases


def run(cases: list[dict], top_k: int) -> list[dict]:
    out = []
    for c in cases:
        root, db = tree_for(c["tree"])
        hits = bi.search(c["claim"], top_k=top_k, exclude=[c["claim_path"]], root=root, db=db, do_refresh=False)
        rank = next((i + 1 for i, h in enumerate(hits) if c["gold"] and is_hit(c, h)), None)
        out.append({"id": c["id"], "layer": c["layer"], "label": c.get("expected_label", "conflict"),
                    "overlap": c.get("overlap"), "has_gold": bool(c["gold"]), "rank": rank,
                    "top1": hits[0]["score"] if hits else 0.0, "n_hits": len(hits)})
    return out


def table(rows: list[dict], by: str) -> None:
    groups: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        groups[r[by] or "?"].append(r)
    print(f"{by:26}{'n':>4}" + "".join(f"{'R@'+str(k):>7}" for k in KS) + f"{'MRR':>7}")
    for key, rs in sorted(groups.items()):
        g = [r for r in rs if r["has_gold"]]
        if not g:
            t = [r["top1"] for r in rs]
            print(f"{key:26}{len(rs):>4}   (no gold) top1 score mean {statistics.mean(t):.1f} max {max(t):.1f}")
            continue
        rec = [sum(1 for r in g if r["rank"] and r["rank"] <= k) / len(g) for k in KS]
        mrr = sum(1 / r["rank"] for r in g if r["rank"]) / len(g)
        print(f"{key:26}{len(g):>4}" + "".join(f"{x:>7.2f}" for x in rec) + f"{mrr:>7.2f}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top-k", type=int, default=5)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    cases = load_cases()
    rows = run(cases, a.top_k)
    for r in rows:
        r["set"] = "A" if r["id"].startswith("A-") else "B"
    print(f"{len(rows)} cases\n")
    table(rows, "set")
    print()
    table(rows, "layer")
    print()
    table([r for r in rows if r["has_gold"]], "overlap")
    neg = [r["top1"] for r in rows if not r["has_gold"]]
    pos = [r["top1"] for r in rows if r["has_gold"] and r["label"] == "conflict"]
    if neg and pos:
        print(f"\ntop-1 score: conflicts median {statistics.median(pos):.1f}  vs  no-gold median {statistics.median(neg):.1f}")
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
