#!/usr/bin/env python3
"""Curate Set A: pick real consistency fixes from candidates.jsonl, typed and capped per class.

A class is one rename (commit, removed-words, added-words). Classes are typed mechanically and
a hand-kept NOISE list drops generic word swaps that only look like renames. At most PER_CLASS
cases are kept per class, spread over different claim files, so one large commit cannot dominate.
"""
from __future__ import annotations

import collections
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).parent
PER_CLASS = 3
# Classes handled by mechanical checks (scripts/check_refs.py, check_question_tree.py): text retrieval cannot find them.
EXCLUDE_TYPES = {"cross_ref", "question_number"}
TARGET = 60
# Classes that look like renames but are ordinary rewording (reviewed by hand).
NOISE_NEW = {"carry", "which", "catastrophe", "number", "decides", "top", "bengio2003neural", "directions", "inside", "gallery",
             "objectives", "generative", "kripke1980naming", "some"}
NOISE_OLD = {"op", "all", "judges", "collapse", "language", "tests", "neither", "section", "databases", "likeness which"}


def classify(old: list[str], new: list[str]) -> str:
    both = old + new
    if any(re.fullmatch(r"q\d+", w) for w in both):
        return "question_number"
    if all(w.isdigit() for w in both):
        return "numeric"
    if any("_" in w for w in both) or {"ch", "sec", "chapter"} & set(both):
        return "cross_ref"
    if all(len(w) <= 2 or w in {"mathcal", "ell_n", "ell_k", "n_pairs"} for w in both):
        return "notation"
    if {"idea", "provisional"} == set(both):
        return "status"
    return "terminology"


def main() -> None:
    rng = random.Random(7)
    cs = [json.loads(l) for l in (HERE / "candidates.jsonl").open()]
    classes: dict[tuple, list[dict]] = collections.defaultdict(list)
    for c in cs:
        if set(c["new_words"]) & NOISE_NEW or set(c["old_words"]) & NOISE_OLD:
            continue
        classes[(c["commit"], tuple(c["old_words"]), tuple(c["new_words"]))].append(c)
    picked: list[dict] = []
    for key, v in sorted(classes.items()):
        rng.shuffle(v)
        seen_files: set[str] = set()
        n = 0
        for c in v:
            if c["claim_path"] in seen_files or not c["gold"]:
                continue
            seen_files.add(c["claim_path"])
            c["type"] = classify(c["old_words"], c["new_words"])
            if c["type"] in EXCLUDE_TYPES:
                continue
            c["class"] = f"{key[0][:7]}:{' '.join(key[1])}=>{' '.join(key[2])}"
            picked.append(c)
            n += 1
            if n >= PER_CLASS:
                break
    # balance: round-robin over types until TARGET
    by_type: dict[str, list[dict]] = collections.defaultdict(list)
    for c in picked:
        by_type[c["type"]].append(c)
    for v in by_type.values():
        rng.shuffle(v)
    out: list[dict] = []
    while len(out) < TARGET and any(by_type.values()):
        for t in sorted(by_type):
            if by_type[t] and len(out) < TARGET:
                out.append(by_type[t].pop())
    with (HERE / "set_a_history.jsonl").open("w") as f:
        for i, c in enumerate(out):
            c["id"] = f"A-{i:03d}"
            c["set"] = "A"
            c["expected_label"] = "conflict"
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(len(out), dict(collections.Counter(c["type"] for c in out)), "classes:", len({c["class"] for c in out}))


if __name__ == "__main__":
    main()
