#!/usr/bin/env python3
"""Validate Set B case files: schema, paths exist in the snapshot, gold quotes are verbatim."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SNAP = HERE.parents[3] / "tmp" / "eval-snapshot"
LAYERS = {"cross_chapter", "corpus_models", "negative"}  # arc and style were dropped: retrieval recall@5 0.23 and 0.20
LABELS = {"conflict", "consistent", "unrelated"}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def validate(path: Path) -> list[str]:
    errs: list[str] = []
    ids: set[str] = set()
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            c = json.loads(line)
        except json.JSONDecodeError as e:
            errs.append(f"{path.name}:{n} bad json: {e}")
            continue
        where = f"{path.name}:{n} {c.get('id')}"
        for k in ("id", "layer", "claim", "claim_path", "expected_label", "gold", "overlap", "rationale"):
            if k not in c:
                errs.append(f"{where} missing {k}")
        if c.get("id") in ids:
            errs.append(f"{where} duplicate id")
        ids.add(c.get("id"))
        if c.get("layer") not in LAYERS:
            errs.append(f"{where} bad layer {c.get('layer')}")
        if c.get("expected_label") not in LABELS:
            errs.append(f"{where} bad label {c.get('expected_label')}")
        if not (SNAP / c.get("claim_path", "")).is_file():
            errs.append(f"{where} claim_path not in snapshot: {c.get('claim_path')}")
        if c.get("expected_label") == "conflict" and not c.get("gold"):
            errs.append(f"{where} conflict without gold")
        if c.get("expected_label") == "unrelated" and c.get("gold"):
            errs.append(f"{where} unrelated must have empty gold")
        for g in c.get("gold", []):
            f = SNAP / g.get("path", "")
            if not f.is_file():
                errs.append(f"{where} gold path missing: {g.get('path')}")
            elif norm(g.get("quote", "")) not in norm(f.read_text()):
                errs.append(f"{where} quote not verbatim in {g['path']}: {g.get('quote', '')[:60]!r}")
    return errs


def main() -> int:
    files = [Path(a) for a in sys.argv[1:]] or sorted(HERE.glob("set_b_*.jsonl"))
    bad = 0
    for f in files:
        errs = validate(f)
        n = sum(1 for l in f.read_text().splitlines() if l.strip())
        print(f"{f.name}: {n} cases, {len(errs)} problems")
        for e in errs:
            print("  ", e)
        bad += len(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
