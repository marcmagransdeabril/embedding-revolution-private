# Consistency eval

Purpose: measure whether the book-consistency check (index + retrieval + model judgment) detects
inconsistencies, per layer, so that a layer that only produces noise can be improved or dropped.

**Validity window.** The book changes constantly. Every case is labelled against a frozen tree:
Set A against the parent of a historical commit, Set B against the commit in `SNAPSHOT`. Scores
describe the *method* on that tree. They say nothing about the current content and must not be
read as a regression suite for the book. Re-generate Set B against a new snapshot when needed.

## Sets
- `set_a_history.jsonl`: 60 real consistency fixes mined from git (`mine_history.py`, `curate_history.py`).
- `set_b_<layer>.jsonl`: authored cases against the snapshot, one file per layer.
- Mechanical checks, not scored here: `scripts/check_refs.py` (labels, cross-references, chapter names), `scripts/structure_check.py` (outlier report).

## Dropped layers
First scoring (retrieval only, recall@5): arc 0.23, style 0.20, history cross-references 0.23. Text retrieval
cannot find these (the claim shares no words with the passage it conflicts with, or holds the new name while the stale
passage holds the old one). Arc and style cases were deleted; cross-reference and question-number cases are covered by
`check_refs.py` and `check_question_tree.py`. Style rules stay in `review-doc`. Revisit only with a different method.

## Set B case schema (one JSON object per line)
```
{"id": "B-arc-01", "set": "B", "layer": "cross_chapter|corpus_models|negative",
 "claim": "1-3 sentences in the book's voice, as if proposed for insertion",
 "claim_path": "chapters/<file>.qmd  (where it would be inserted)",
 "expected_label": "conflict|consistent|unrelated",
 "conflict_type": "short phrase, e.g. 'model dimension', 'argument order', 'exercise style' (null if not conflict)",
 "gold": [{"path": "chapters/<other>.qmd", "quote": "verbatim substring of the snapshot file"}],
 "overlap": "high|low   (low = claim and gold share almost no distinctive words)",
 "rationale": "one sentence: why it conflicts, or why it does not"}
```
For `consistent` and `unrelated` cases `gold` is `[]` for unrelated and lists the supporting passage
for consistent ones. Quotes are checked verbatim against `tmp/eval-snapshot/` by `validate_cases.py`.

## Snapshot
`SNAPSHOT` holds the commit. Export it with
`git archive $(cat SNAPSHOT) chapters parts notes index.qmd README.md code .github/skills | tar -x -C tmp/eval-snapshot`.
