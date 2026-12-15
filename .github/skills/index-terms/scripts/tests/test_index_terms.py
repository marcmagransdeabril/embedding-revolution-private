import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import index_terms as it  # noqa: E402

TEXT = """---
status: provisional
---

# Title

A singular value decomposition factors a matrix. The PPMI matrix is sparse, and PPMI is built from counts.

```python
singular = 1
```

Another paragraph says singular values again.

## Exercises

Compute the singular values of a matrix.
"""


def dec(**accepted):
    return {"accepted": accepted, "rejected": []}


def test_markers_are_inserted_in_prose_only_and_text_is_unchanged():
    new, stats = it.apply_decisions(TEXT, dec(**{"singular value": {"variants": ["singular value"]}}))
    assert it.strip_index(new) == TEXT
    assert stats["singular value"] == 2  # two prose paragraphs, not the code block nor Exercises
    assert new.count("\\index{singular value}") == 2


def test_one_entry_per_paragraph_and_idempotent():
    d = dec(PPMI={})
    once, _ = it.apply_decisions(TEXT, d)
    assert once.count("\\index{PPMI}") == 1
    twice, _ = it.apply_decisions(once, d)
    assert twice == once


def test_section_scope_gives_one_entry_per_section():
    text = "# A\n\nfoo here.\n\nfoo again.\n\n# B\n\nfoo there.\n"
    new, stats = it.apply_decisions(text, dec(foo={"scope": "section"}))
    assert stats["foo"] == 2


def test_masked_regions_are_not_indexed():
    text = "# A\n\nSee `foo`, $foo$, [a](http://x/foo) and @sec-foo.\n\n::: {.questions}\nfoo?\n:::\n"
    _, stats = it.apply_decisions(text, dec(foo={}))
    assert stats["foo"] == 0


def test_candidates_find_rare_repeated_words_and_skip_decided_ones():
    text = "# A\n\nThe eigenvector helps. Each eigenvector is unit length. The server and the eigenvector.\n"
    c = it.find_candidates(text, {"accepted": {}, "rejected": []})
    assert any("eigenvector" in x["forms"] for x in c)
    c = it.find_candidates(text, {"accepted": {}, "rejected": ["eigenvector"]})
    assert not any("eigenvector" in x["forms"] for x in c)


def test_auto_accept_respects_threshold_and_is_marked():
    d = {"accepted": {}, "rejected": []}
    cands = [
        {"kind": "word", "forms": {"eigenvector": 5, "eigenvectors": 3}, "count": 8, "acronym": False, "score": 30},
        {"kind": "phrase", "forms": {"nearer than": 13}, "count": 13, "acronym": False, "score": 39},
        {"kind": "word", "forms": {"sgns": 22}, "count": 22, "acronym": True, "score": 79},
        {"kind": "word", "forms": {"minor": 2}, "count": 2, "acronym": False, "score": 3},
    ]
    added = it.accept_candidates(d, cands, 12)
    assert added == ["eigenvector", "SGNS"]
    assert d["accepted"]["eigenvector"]["auto"] is True
    assert d["accepted"]["eigenvector"]["scope"] == "section"


def test_skip_list_covers_plurals_and_drops_unreviewed_entries(tmp_path):
    f = tmp_path / "skip.txt"
    f.write_text("skip:\n  # c\n  - sample\n")
    skip = it.load_skip(f)
    assert it.is_skipped(["samples"], skip) and not it.is_skipped(["cosine"], skip)
    d = {"accepted": {"sample": {"variants": ["sample"], "auto": True}, "kept": {"variants": ["sample"]}}, "rejected": []}
    assert it.drop_skipped_auto(d, skip) == ["sample"]
    assert "kept" in d["accepted"]


def test_math_and_raw_latex_are_masked():
    text = "# A\n\nWord $x = foo\nbar$ and \\pagebreak and \\(foo\\) end.\n\n\\begin{aligned} foo \\end{aligned}\n"
    assert "foo" not in it.mask_text(text) and "pagebreak" not in it.mask_text(text)
