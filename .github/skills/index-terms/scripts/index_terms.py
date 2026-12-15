#!/usr/bin/env python3
"""Index of terms: find unusual words in a chapter, record them, preview `\\index{...}` insertion.

Adapted from the little-book `scripts/index_terms.py` (English only). The chapter sources stay free of
`\\index` clutter: the decisions live in `index-decisions/index.yml` (one file for the whole book), and the processed copy is only ever
written to a separate file (`--preview --output`); the source `.qmd` is never modified.

Modes
  --candidates  Rank words that are rare in general English (`wordfreq`, a pre-computed corpus) but repeated in
                the chapter, acronyms, words the author set in italics or bold, and repeated multi-word phrases.
                Terms already accepted or rejected are left out. Written to tmp/index-candidates/<stem>.json.
  --auto        Add every single-word candidate whose score is at least `--min-score` to `accepted` in the decisions file
                (marked `auto: true` so a reviewer can find and prune them). Never touches the chapter.
  --accept "a;b"  with --auto: also accept the named candidates (words or phrases) whatever their score.
  --preview     Report what an insertion would do (entries per term, accepted terms that never occur) and, with
                `--output PATH`, write the processed copy.

With `--all` instead of a stem, every chapter in chapters/ (except solutions) is processed.

Skip list: index-decisions/skip_words.yml (`skip:` list, whole book). Matching is by stem, so
`sample` also skips `samples`. A phrase is skipped when it contains a skipped word. Enlarge it by hand: it is
kept apart from the `rejected` list. `--auto` first drops the unreviewed
(`auto: true`) entries that the skip list now covers, then adds new ones.

Decisions file
  accepted:
    polynomial: {variants: [polynomial, polynomials], scope: paragraph}   # scope: paragraph (default) | section
    PPMI: {see: [Positive Pointwise Mutual Information]}                   # -> \\index{alt|see{key}}
  rejected: [server, multiplications]

Insertion rules: only prose is touched (front matter, code, math, headings, tables, captions, div fences, links,
cross-references, questions/answers/tests blocks and the Exercises / Question and Answer / Candidate Sections
sections are masked). At most one entry per term per paragraph or section; idempotent; the text is never altered
beyond the `\\index{}` markers (checked before use).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
CHAPTERS_DIR = ROOT / "chapters"
DECISIONS_DIR = ROOT / "index-decisions"
CANDIDATES_DIR = ROOT / "tmp" / "index-candidates"
INDEX_FILE = DECISIONS_DIR / "index.yml"        # the index of the whole book
SKIP_FILE = DECISIONS_DIR / "skip_words.yml"    # words that are never index terms, whole book
NOT_CHAPTERS = {"solutions"}

WORD_CHARS = r"A-Za-zÀ-ÖØ-öø-ÿ0-9_"
WORD_RE = re.compile(rf"[^\W\d_][{WORD_CHARS}-]*[^\W_]|[^\W\d_]", re.UNICODE)
STOPWORDS = set(
    "a an and are as at be but by for from has have if in into is it its of on or so such that the their then "
    "there these this to was were which will with without not no we you our your can may each per via than "
    "also more most less least other another both either neither between among over under about above below "
    "when where while whose who whom what why how all any some one two three first second third same only just "
    "very much many few own being been does did do done had having he she they them his her theirs would could "
    "should might must shall upon within across through during before after again further once here".split()
)
SKIP_DIV = re.compile(r"\.(questions|answers|test)\b")
# `##` sections whose content is not indexed (each runs to the next heading of the same or higher level).
SKIP_SECTION = re.compile(r"^(#{1,6})\s+(Question and Answer|Exercises|Candidate Sections)\b", re.MULTILINE)
INDEX_RE = re.compile(r"\\index\{((?:[^{}]|\{[^{}]*\})*)\}")
HEADING_RE = re.compile(r"^#{1,6}\s")


# --- masking: hide everything that must not be indexed, preserving offsets -----------------------------------


def _blank(match: re.Match) -> str:
    return re.sub(r"[^\n]", " ", match.group(0))


def _mask_blocks(lines: list[str]) -> list[str]:
    out: list[str] = []
    in_fence, fence, depth, skip_depth = False, "", 0, None
    for line in lines:
        s = line.strip()
        if in_fence:
            out.append(" " * len(line))
            if s.startswith(fence):
                in_fence = False
            continue
        if s.startswith("```") or s.startswith("~~~"):
            in_fence, fence = True, s[:3]
            out.append(" " * len(line))
            continue
        if s.startswith(":::"):
            if re.match(r":::+\s*\S", s):
                depth += 1
                if skip_depth is None and SKIP_DIV.search(s):
                    skip_depth = depth
            else:
                if skip_depth == depth:
                    skip_depth = None
                depth = max(0, depth - 1)
            out.append(" " * len(line))
            continue
        if skip_depth is not None or HEADING_RE.match(line) or s.startswith(("|", ": ", "![", "<!--")):
            out.append(" " * len(line))
            continue
        out.append(line)
    return out


def _skipped_sections(text: str) -> list[tuple[int, int]]:
    spans = []
    for m in SKIP_SECTION.finditer(text):
        level = len(m.group(1))
        nxt = re.compile(rf"^#{{1,{level}}}\s", re.MULTILINE).search(text, m.end())
        spans.append((m.start(), nxt.start() if nxt else len(text)))
    return spans


def mask_text(text: str) -> str:
    """*text* with all non-indexable regions replaced by spaces (offsets and newlines preserved)."""
    m = re.match(r"---\n.*?\n---\n", text, re.DOTALL)
    front = m.end() if m else 0
    masked = "\n".join(_mask_blocks(text[front:].split("\n")))
    for pattern in (
        r"<!--.*?-->", r"\$\$.*?\$\$", r"\\\[.*?\\\]", r"\\\(.*?\\\)",
        r"(?<![\\$])\$(?![\s$])[^$]{1,400}?(?<![\s\\])\$(?!\d)", r"\\begin\{(\w+\*?)\}.*?\\end\{\1\}", r"``[^`]*``", r"\\[A-Za-z]+\*?", r"`[^`\n]*`",
        r"\\index\{(?:[^{}]|\{[^{}]*\})*\}", r"\]\([^)\n]*\)", r"@[A-Za-z][\w:-]*", r"\{[#.=][^}\n]*\}",
        r"https?://\S+", r"\[@[^\]\n]*\]",
    ):
        masked = re.sub(pattern, _blank, masked, flags=re.DOTALL)
    masked = re.sub(r"[^\n]", " ", text[:front]) + masked
    for a, b in _skipped_sections(text):
        masked = masked[:a] + re.sub(r"[^\n]", " ", masked[a:b]) + masked[b:]
    return masked


# --- helpers -------------------------------------------------------------------------------------------------


def strip_index(text: str) -> str:
    return INDEX_RE.sub("", text)


def index_entry(key: str) -> str:
    """`\\index` argument for *key*, with a sort key if it has non-ASCII characters."""
    folded = "".join(c for c in unicodedata.normalize("NFKD", key) if not unicodedata.combining(c))
    return key if folded == key else f"{folded}@{key}"


def entry_key(entry: str) -> str:
    base = re.sub(r"\|.*$", "", entry)
    return base.split("@", 1)[1] if "@" in base and "!" not in base else base


def paragraphs(text: str) -> list[tuple[int, int]]:
    spans, pos = [], 0
    for m in re.finditer(r"\n[ \t]*\n", text):
        spans.append((pos, m.start()))
        pos = m.end()
    spans.append((pos, len(text)))
    return spans


def sections(text: str) -> list[tuple[int, int]]:
    starts = sorted({0} | {m.start() for m in re.finditer(r"^#{1,6}\s", text, re.MULTILINE)})
    return list(zip(starts, starts[1:] + [len(text)]))


def source_path(stem: str) -> Path:
    return CHAPTERS_DIR / f"{stem}.qmd"


def load_decisions(path: Path = INDEX_FILE) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    data = data or {}
    data["accepted"] = data.get("accepted") or {}
    data["rejected"] = data.get("rejected") or []
    return data


def save_decisions(decisions: dict, path: Path = INDEX_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = "# Index terms of the whole book (see .github/skills/index-terms/SKILL.md). `auto: true` = added by --auto, not yet reviewed.\n"
    out = {"accepted": {k: decisions["accepted"][k] for k in sorted(decisions["accepted"], key=str.lower)},
           "rejected": sorted(set(decisions["rejected"]))}
    path.write_text(header + yaml.safe_dump(out, sort_keys=False, allow_unicode=True, default_flow_style=None, width=120),
                    encoding="utf-8")


# --- skip list -----------------------------------------------------------------------------------------------


def load_skip(path: Path = SKIP_FILE) -> set[str]:
    """Stems of the words in the skip list (`skip:` list of words or phrases)."""
    import snowballstemmer

    stemmer = snowballstemmer.stemmer("english")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    return {stemmer.stemWord(w) for line in (data or {}).get("skip") or [] for w in WORD_RE.findall(str(line).lower())}


def is_skipped(forms: list[str], skip: set[str]) -> bool:
    """True when any word of any form is in the skip list (by stem)."""
    import snowballstemmer

    stemmer = snowballstemmer.stemmer("english")
    return any(stemmer.stemWord(w.lower()) in skip for f in forms for w in WORD_RE.findall(f))


def drop_skipped_auto(decisions: dict, skip: set[str]) -> list[str]:
    """Remove unreviewed (`auto: true`) accepted terms now covered by the skip list."""
    gone = [k for k, spec in decisions["accepted"].items()
            if (spec or {}).get("auto") and is_skipped([k] + list(spec.get("variants") or []), skip)]
    for k in gone:
        del decisions["accepted"][k]
    return gone


# --- insertion -----------------------------------------------------------------------------------------------


def expand_variants(key: str, variants: list[str] | None) -> list[str]:
    out = list(variants or [key])
    for v in list(out):
        if re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", v):  # plural of the last word
            out.append(v + ("es" if re.search(r"(s|x|z|ch|sh)$", v, re.I) else "s"))
    seen, uniq = set(), []
    for v in out:
        if v.lower() not in seen:
            seen.add(v.lower())
            uniq.append(v)
    return uniq


def variant_regex(variants: list[str]) -> re.Pattern:
    parts = [r"\s+".join(re.escape(w) for w in v.split()) for v in sorted(variants, key=len, reverse=True)]
    return re.compile(rf"(?<![{WORD_CHARS}])(?:{'|'.join(parts)})(?![{WORD_CHARS}])", re.IGNORECASE)


def apply_decisions(text: str, decisions: dict) -> tuple[str, dict[str, int]]:
    """(new text, insertions per key). The text is never altered beyond `\\index{}` markers."""
    stats: dict[str, int] = {}
    inserts: list[tuple[int, str]] = []
    masked = mask_text(text)
    for key, spec in decisions["accepted"].items():
        spec = spec or {}
        marker = "\\index{" + index_entry(key) + "}"
        spans = sections(text) if spec.get("scope") == "section" else paragraphs(text)
        rx = variant_regex(expand_variants(key, spec.get("variants")))
        n = 0
        for start, end in spans:
            if marker in text[start:end]:
                continue
            m = rx.search(masked, start, end)
            if m:
                inserts.append((m.end(), marker))
                n += 1
        stats[key] = n
        for alt in spec.get("see") or []:
            see = "\\index{" + index_entry(alt) + "|see{" + key + "}}"
            m = variant_regex([alt]).search(masked)
            if m and see not in text:
                inserts.append((m.end(), see))
                stats[f"{alt} (see {key})"] = 1
    new_text = text
    for pos, marker in sorted(set(inserts), key=lambda x: x[0], reverse=True):
        new_text = new_text[:pos] + marker + new_text[pos:]
    if strip_index(new_text) != strip_index(text):  # safety net
        raise RuntimeError("index insertion would change the text beyond \\index markers")
    return new_text, stats


# --- candidates ----------------------------------------------------------------------------------------------


def style_spans(masked: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for m in re.finditer(r"(\*{1,2})([^*\n]{2,60}?)\1", masked):
        span = m.group(2).strip().lower()
        if len(span.split()) <= 4:  # whole italic sentences are not terms
            found.setdefault(span, "bold" if len(m.group(1)) == 2 else "italic")
    return found


def find_candidates(text: str, decisions: dict, zipf_max: float = 2.6, min_count: int = 2, ngram_min_count: int = 3,
                    skip: set[str] | None = None):
    import snowballstemmer
    from wordfreq import zipf_frequency

    stemmer = snowballstemmer.stemmer("english")
    skip = load_skip() if skip is None else skip
    masked = mask_text(text)
    indexed = {entry_key(e).lower() for e in INDEX_RE.findall(text)}
    known = {k.lower() for k in decisions["accepted"]} | {r.lower() for r in decisions["rejected"]}
    known |= {v.lower() for s in decisions["accepted"].values() for v in (s or {}).get("variants", [])}
    stem_of = lambda ws: {stemmer.stemWord(w) for k in ws for w in WORD_RE.findall(k)}  # noqa: E731
    known_stems, indexed_stems = stem_of(known), stem_of(indexed)

    styled = style_spans(masked)
    flat = re.sub(r"\s+", " ", masked)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?:])\s+", flat) if s.strip()]
    tokens = [m.group(0) for m in WORD_RE.finditer(masked)]
    counts = Counter(t.lower() for t in tokens)
    forms_by_stem: dict[str, Counter] = defaultdict(Counter)
    for w, n in counts.items():
        forms_by_stem[stemmer.stemWord(w)][w] += n
    upper = {t.lower() for t in tokens if t.isupper() and len(t) >= 2}

    cands: list[dict] = []
    for stem, forms in forms_by_stem.items():
        total = sum(forms.values())
        if re.fullmatch(r"[a-z]\d+", stem):  # labels such as Q13
            continue
        if total < min_count or len(stem) < 3 or stem in known_stems or stem in indexed_stems or stem in skip:
            continue
        zipf = min(zipf_frequency(w, "en") for w in forms)
        acronym = any(w in upper for w in forms)
        emphasised = [w for w in forms if w in styled and zipf_frequency(w, "en") < 4.5]
        if zipf > zipf_max and not acronym and not emphasised:
            continue
        cands.append({
            "kind": "word", "forms": dict(forms.most_common()), "count": total, "zipf": round(zipf, 2),
            "acronym": acronym, "style": sorted({styled[w] for w in emphasised}),
            "score": round(total * (3.6 - min(zipf, 3.5)) + (5 if emphasised else 0), 1),
        })

    low = [t.lower() for t in tokens]
    grams: Counter = Counter()
    for n in (2, 3):
        for i in range(len(low) - n + 1):
            g = low[i:i + n]
            if g[0] in STOPWORDS or g[-1] in STOPWORDS or len(g[0]) < 3 or len(g[-1]) < 3:
                continue
            grams[" ".join(g)] += 1
    flat_low = flat.lower()
    for gram, n in grams.items():
        if n < ngram_min_count:
            continue
        real = len(re.findall(rf"(?<![{WORD_CHARS}]){re.escape(gram)}(?![{WORD_CHARS}])", flat_low))
        words = gram.split()
        if real < ngram_min_count or all(zipf_frequency(w, "en") >= 3.6 for w in words):
            continue
        if stem_of(words) <= known_stems or gram in indexed or stem_of(words) & skip:
            continue
        cands.append({
            "kind": "phrase", "forms": {gram: real}, "count": real,
            "zipf": round(min(zipf_frequency(w, "en") for w in words), 2), "acronym": False,
            "style": [styled[gram]] if gram in styled else [], "score": round(real * 1.5 * len(words), 1),
        })

    for c in cands:
        form = next(iter(c["forms"]))
        pat = re.compile(rf"(?<![{WORD_CHARS}]){re.escape(form)}(?![{WORD_CHARS}])", re.IGNORECASE)
        c["context"] = [s[:240] for s in sentences if pat.search(s)][:2]
    return sorted(cands, key=lambda c: -c["score"])


def accept_candidates(decisions: dict, cands: list[dict], min_score: float, kinds=("word",)) -> list[str]:
    """Add candidates with score >= *min_score* to `accepted`; return the new keys."""
    added = []
    for c in cands:
        if c["score"] < min_score or c["kind"] not in kinds:  # phrases are left to the reviewer (too noisy to auto-accept)
            continue
        forms = list(c["forms"])
        key = forms[0].upper() if c["acronym"] else min(forms, key=len)  # shortest form = singular
        if c["acronym"]:
            forms = [key] + [f for f in forms if f != key.lower()]
        if key in decisions["accepted"]:
            continue
        spec: dict = {"variants": forms, "auto": True}
        if c["count"] >= 8:
            spec["scope"] = "section"  # ubiquitous terms: one entry per section keeps the index useful
        decisions["accepted"][key] = spec
        added.append(key)
    return added


def accept_named(decisions: dict, cands: list[dict], names: set[str]) -> list[str]:
    """Accept the candidates (words or phrases) the reviewer named, whatever their score."""
    pick = [c for c in cands if names & {f.lower() for f in c["forms"]}]
    return accept_candidates(decisions, pick, 0, kinds=("word", "phrase"))


def chapter_stems() -> list[str]:
    return sorted(p.stem for p in CHAPTERS_DIR.glob("*.qmd") if p.stem not in NOT_CHAPTERS)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("stem", nargs="?", help="chapter stem, e.g. 'meaning_as_likeness'")
    ap.add_argument("--all", action="store_true", help="process every chapter")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--candidates", action="store_true")
    mode.add_argument("--auto", action="store_true")
    mode.add_argument("--preview", action="store_true")
    ap.add_argument("--output", type=Path, help="with --preview and a stem: write the processed .qmd here")
    ap.add_argument("--accept", default="", help="with --auto: also accept these candidates (words or phrases, ';'-separated)")
    ap.add_argument("--zipf-max", type=float, default=2.6)
    ap.add_argument("--min-count", type=int, default=2)
    ap.add_argument("--min-score", type=float, default=6.0, help="with --auto: minimum candidate score")
    ap.add_argument("--limit", type=int, default=150)
    args = ap.parse_args(argv)
    if not args.stem and not args.all:
        ap.error("give a chapter stem or --all")

    stems = chapter_stems() if args.all else [args.stem]
    texts = {}
    for stem in stems:
        if not source_path(stem).exists():
            print(f"error: {source_path(stem)} not found", file=sys.stderr)
            return 1
        texts[stem] = source_path(stem).read_text(encoding="utf-8")
    decisions = load_decisions()

    if args.candidates:
        CANDIDATES_DIR.mkdir(parents=True, exist_ok=True)
        for stem, text in texts.items():
            cands = find_candidates(text, decisions, zipf_max=args.zipf_max, min_count=args.min_count)[: args.limit]
            out = CANDIDATES_DIR / f"{stem}.json"
            out.write_text(json.dumps(cands, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"{stem}: {len(cands)} candidates -> {out.relative_to(ROOT)}")
    elif args.auto:
        dropped = drop_skipped_auto(decisions, load_skip())
        names = {n.strip().lower() for n in args.accept.split(";") if n.strip()}
        for stem, text in texts.items():  # decisions grow as we go: a term accepted in one chapter is known in the next
            cands = find_candidates(text, decisions, zipf_max=args.zipf_max, min_count=args.min_count)[: args.limit]
            added = accept_candidates(decisions, cands, args.min_score)
            added += accept_named(decisions, cands, names) if names else []
            print(f"{stem}: {len(added)} added")
        save_decisions(decisions)
        print(f"{len(dropped)} dropped (skip list) -> {INDEX_FILE.relative_to(ROOT)}, {len(decisions['accepted'])} terms")
    else:
        total: Counter = Counter()
        for stem, text in texts.items():
            new_text, stats = apply_decisions(text, decisions)
            total.update(stats)
            print(f"{stem}: {sum(stats.values())} entries")
            if args.output and not args.all:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(new_text, encoding="utf-8")
        if args.all:  # "never occurs" is a book-level question
            for key in decisions["accepted"]:
                if not total[key]:
                    print(f"WARNING: accepted term '{key}' never occurs in prose")
    return 0


if __name__ == "__main__":
    sys.exit(main())
