#!/usr/bin/env python3
"""Evaluate the Wikipedia fallback of ground_check.py on claims about open problems and negative results.

No paper of `references/` states "nobody knows whether X", so these claims end as "not found" with the corpus alone.
For each claim of `gold_open_claims.jsonl` the script asks whether the evidence returned contains the entity of the
claim and one of the terms that settle it (true claims: the open status; false claims: the proof that closes it).

    corpus only   = search_index over references/ (what the skill did before the fallback)
    + fallback    = the same, then search_wikipedia when the corpus gives no evidence

Needs the network. Usage: .venv/bin/python .github/skills/ground-truth-review/eval/eval_open_claims.py [--verbose]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from ground_check import DEFAULT_DB_PATH, search_index, search_wikipedia  # noqa: E402

CLAIMS = HERE / "gold_open_claims.jsonl"


def has_evidence(text: str, entity: str, terms: list[str]) -> bool:
    low = text.lower()
    return entity.lower() in low and any(t.lower() in low for t in terms)


def corpus_resolves(claim: dict, db: Path, top_k: int) -> bool:
    hits = search_index(db, claim["claim"], top_k=top_k)["hits"]
    return any(has_evidence(h["snippet"], claim["entity"], claim["evidence_terms"]) for h in hits)


def wikipedia_resolves(claim: dict, top_k: int) -> bool:
    out = search_wikipedia(claim["claim"], top_k=top_k)
    return any(
        claim["entity"].lower() in h["title"].lower()
        and has_evidence(h["snippet"] + " " + h["intro"], claim["entity"], claim["evidence_terms"])
        for h in out["hits"]
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH)
    ap.add_argument("--top-k", type=int, default=3)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    claims = [json.loads(line) for line in CLAIMS.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = []
    for c in claims:
        corpus = corpus_resolves(c, args.db_path, args.top_k)
        wiki = corpus or wikipedia_resolves(c, args.top_k)
        time.sleep(0.5)  # be polite to the API
        rows.append((c, corpus, wiki))
        if args.verbose:
            print(f"{c['id']} [{c['expected_label']}] corpus={corpus} +fallback={wiki}  {c['claim'][:70]}")
    for label in ("true", "false", "all"):
        sel = [r for r in rows if label == "all" or r[0]["expected_label"] == label]
        n = len(sel)
        a = sum(r[1] for r in sel)
        b = sum(r[2] for r in sel)
        print(f"{label:>5} claims (n={n:2d}): corpus only {a}/{n} = {a / n:.0%}   with Wikipedia fallback {b}/{n} = {b / n:.0%}")


if __name__ == "__main__":
    main()
