---
name: index-terms
description: "Find unusual words and phrases in a chapter (rare in general English, repeated, acronyms, words the author set in italics or bold) and record them automatically as index terms in index-decisions/index.yml, without touching the chapter text. Use when: a chapter was written or changed and its index terms must be added or pruned, building or refreshing the index of terms, or checking that accepted terms still occur."
---

# Index terms

The chapters stay free of `\index{...}`. The index is one file for the whole book, `index-decisions/index.yml`, with the words that are never terms in `index-decisions/skip_words.yml`, and `scripts/index_terms.py` (in this skill) finds candidates, records them and previews the markers. It is a port of the little-book script, English only.

"Unusual" is measured against a general corpus: `wordfreq` ships pre-computed English frequencies (Zipf scale), so there is no corpus to build. A word is a candidate when it is rare there (Zipf ≤ 2.6) and repeated in the chapter, or is an acronym, or is in italics/bold and not common. Repeated multi-word phrases are candidates too. Words are grouped by stem (`polynomial`/`polynomials`).

## Procedure

Run from the repository root with the venv (`pip install -r requirements.txt` provides `wordfreq` and `snowballstemmer`). `<stem>` can be replaced by `--all` (every chapter except solutions). The decisions are global: a term accepted from one chapter is indexed wherever it occurs in the book.

```
S=.github/skills/index-terms/scripts/index_terms.py
.venv/bin/python $S <stem> --candidates     # ranked list -> tmp/index-candidates/<stem>.json, nothing written
.venv/bin/python $S --all --auto            # accept every single-word candidate with score >= 6 into index-decisions/index.yml
.venv/bin/python $S --all --auto --accept "cosine similarity;gradient descent"   # also accept named words or phrases
.venv/bin/python $S --all --preview        # entries per chapter; WARNING for accepted terms that occur nowhere in the book
.venv/bin/python $S <stem> --preview --output tmp/<stem>.indexed.qmd   # the chapter with \index markers, for inspection
```

1. `--all --auto` for a first pass (`--min-score` to tune). Single words only; phrases stay in `--candidates` and are accepted by name with `--accept`. Auto-added entries carry `auto: true`.
2. Read `index-decisions/index.yml`. Put every word that is not a term in `index-decisions/skip_words.yml` (`skip:` list so `sample` also skips `samples`; a phrase is skipped when it contains a skipped word). Rerun `--all --auto`: it first drops the unreviewed (`auto: true`) entries the skip list now covers, then adds new ones. Beware that matching is by stem: `decode` also skips `decoder`.
3. Review the rest by hand in `index.yml` and delete `auto: true` from the terms you keep (reviewed entries are never dropped by the skip list). Proper names get their capital letter in the key (`WordNet`, `Tversky`); matching is case-insensitive. Borderline terms go to the author.
4. Keep keys canonical: singular, lowercase except acronyms and proper names; one key per concept (other surface forms in `variants`, alternative names in `see`); `scope: section` for terms that would appear on nearly every page.
5. Run `--all --preview` and fix every `WARNING`, then `.venv/bin/python -m pytest .github/skills/index-terms/scripts/tests -q`.

## Rules

- The script never edits a chapter. It only edits `index-decisions/index.yml`. Index markers are invisible, so no `*word*` is added to the text; italics for a term where it is defined stay the author's choice.
- Prose only: front matter, code, math (`$..$`, `$$..$$`, `\(..\)`, `\begin..\end`), raw LaTeX commands, headings, tables, captions, links, citations, cross-references, `questions`/`answers`/`test` blocks and the *Exercises*, *Question and Answer* and *Candidate Sections* sections are skipped.
- Re-running is safe: terms already accepted or rejected are never proposed again.

## In the build

Finding terms happens only when this skill is called. The PDF build only applies the decisions, with no search:

- `filters/book-index.lua` (PDF filters in `_quarto.yml`) inserts `\index{key}` after the terms of `index-decisions/index.yml` in every chapter. Quarto renders the book as one document, so the chapter is read from the level-1 heading id `sec-ch-<stem with - for _>`. Parts, the preface and `solutions` get no entries. Same prose-only rules and one entry per term per paragraph (per section with `scope: section`).
- `styles/oreilly-preamble.tex` loads `makeidx` and calls `\makeindex`; `styles/index-print.tex` (`include-after-body`) prints the index at the end. Quarto runs `makeindex` itself.
- HTML and EPUB are unaffected.
