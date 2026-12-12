#!/usr/bin/env python3
"""Layer 5: structural consistency of chapters (length, sections, exercises, references).

Deterministic, no retrieval and no model. For each chapter it computes a profile and flags the
metrics that are outliers relative to the other chapters (robust z-score from the median and the
MAD, so one huge chapter does not hide itself). Flags are questions for the author, not errors:
the book may be uneven on purpose. Norms can be set explicitly in NORMS to override the statistics.

Usage: structure_check.py [--root DIR] [--chapters a.qmd b.qmd] [--z 2.5] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

REPO = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
# Explicit norms win over statistics, e.g. {"words": (1500, 9000)}. Empty = purely statistical.
NORMS: dict[str, tuple[float, float]] = {}
SKIP = {"solutions.qmd"}  # answers chapter, structured differently


def profile(text: str) -> dict[str, float]:
    body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)
    words = len(body.split())
    heads = [m.start() for m in re.finditer(r"^##+ ", body, re.M)]
    cuts = [0, *heads, len(body)]
    sec_words = [len(body[a:b].split()) for a, b in zip(cuts, cuts[1:]) if body[a:b].strip()]
    cites = re.findall(r"\[@[\w:-]+|;\s*@[\w:-]+", body)
    keys = set(re.findall(r"@([A-Za-z][\w-]*\d{4}[\w-]*|[a-z]+\d{4}\w*)", body))
    k = max(words, 1) / 1000
    return {
        "words": words,
        "headings_per_kw": len(heads) / k,
        "max_section_words": max(sec_words, default=0),
        "exercises": len(re.findall(r"\{\.test", body)),
        "exercises_per_kw": len(re.findall(r"\{\.test", body)) / k,
        "citations_per_kw": len(cites) / k,
        "distinct_refs": len(keys),
        "figures": len(re.findall(r"^!\[", body, re.M)),
    }


def robust_z(x: float, xs: list[float]) -> float:
    med = statistics.median(xs)
    mad = statistics.median(abs(v - med) for v in xs) * 1.4826 or (statistics.pstdev(xs) or 1.0)
    return (x - med) / mad


def check(files: dict[str, str], z_cut: float = 2.5) -> dict[str, list[dict]]:
    profs = {n: profile(t) for n, t in files.items() if n not in SKIP}
    flags: dict[str, list[dict]] = {n: [] for n in profs}
    for metric in next(iter(profs.values())):
        xs = [p[metric] for p in profs.values()]
        for n, p in profs.items():
            lo_hi = NORMS.get(metric)
            if lo_hi:
                if not lo_hi[0] <= p[metric] <= lo_hi[1]:
                    flags[n].append({"metric": metric, "value": round(p[metric], 2), "why": f"outside norm {lo_hi}"})
                continue
            z = robust_z(p[metric], xs)
            if abs(z) >= z_cut:
                flags[n].append({"metric": metric, "value": round(p[metric], 2), "z": round(z, 1),
                                 "why": f"{'high' if z > 0 else 'low'} vs median {statistics.median(xs):.1f}"})
    return flags


def load(root: Path, only: list[str] | None) -> dict[str, str]:
    return {p.name: p.read_text() for p in sorted((root / "chapters").glob("*.qmd")) if not only or p.name in only}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=REPO)
    ap.add_argument("--chapters", nargs="*")
    ap.add_argument("--z", type=float, default=2.5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    flags = check(load(a.root, None), a.z)
    if a.chapters:
        flags = {k: v for k, v in flags.items() if k in a.chapters}
    if a.json:
        print(json.dumps(flags, indent=1))
    else:
        for n, fs in flags.items():
            for f in fs:
                print(f"{n:32} {f['metric']:20} {f['value']:>8}  {f['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
