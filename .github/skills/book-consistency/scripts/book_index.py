#!/usr/bin/env python3
"""Incremental BM25 index over the book's own files (the "consistency" corpus).

This is the book-side counterpart of ground-truth-review. It is a CACHE: every row is
derived from the files, the database lives in tmp/ (gitignored) and can be deleted at any
time. Its content is never evidence for a factual claim; it only answers "what have we
already written, defined or decided about this?".

Usage:
  book_index.py refresh                     bring the index in line with the files (idempotent)
  book_index.py search "query" [--exclude PATH ...] [--kind prose|code|skill|note] [--top-k 5]
  book_index.py stats

`search` always runs `refresh` first (cheap: unchanged files are skipped by mtime/size,
then by hash), so a query can never see a stale index, with or without git hooks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

SCHEMA_VERSION = "1"
MAX_CHARS = 1400  # merge adjacent blocks up to this size; a single block is never cut

# (glob relative to repo root, kind). Order matters only for readability.
SOURCES: list[tuple[str, str]] = [
    ("chapters/*.qmd", "prose"),
    ("parts/*.qmd", "prose"),
    ("index.qmd", "prose"),
    ("README.md", "prose"),
    ("notes/*.md", "note"),
    ("notes/*.qmd", "note"),
    (".github/skills/*/SKILL.md", "skill"),
    ("code/**/*.py", "code"),
]
SKIP_PARTS = {".cache", "__pycache__", ".venv", "tmp", "_book"}


def repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / ".git").exists():
            return p
    return start


REPO_ROOT = repo_root(Path(__file__).resolve())
DEFAULT_DB = REPO_ROOT / "tmp" / ".book-index" / "index.sqlite"


# ----------------------------------------------------------------------------- chunking
def _blocks(text: str, kind: str) -> list[tuple[int, int, str]]:
    """Split into (first_line, last_line, text) blocks; fenced code stays in one block."""
    lines = text.split("\n")
    out: list[tuple[int, int, str]] = []
    cur: list[str] = []
    start = 0
    in_fence = False
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
        is_heading = kind != "code" and not in_fence and re.match(r"^#{1,6}\s+\S", ln)
        if not in_fence and (not ln.strip() or is_heading):
            if cur:
                out.append((start + 1, i, "\n".join(cur)))
                cur = []
            if is_heading:  # a heading is always a block of its own
                out.append((i + 1, i + 1, ln))
            continue
        if not cur:
            start = i
        cur.append(ln)
    if cur:
        out.append((start + 1, len(lines), "\n".join(cur)))
    return out


def chunk_file(rel: str, text: str, kind: str) -> list[dict]:
    """Chunks keep the heading path so a hit says where it lives (e.g. 'Meaning as Likeness > Gallery')."""
    # drop YAML front matter but keep line numbers right
    body = text
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            body = "\n" * (text[: end + 5].count("\n")) + text[end + 5 :]
    chunks: list[dict] = []
    heading_stack: list[tuple[int, str]] = []
    pending: list[tuple[int, int, str]] = []
    pending_heading = ""

    def flush() -> None:
        nonlocal pending
        if pending:
            chunks.append(
                {
                    "heading": pending_heading,
                    "line_start": pending[0][0],
                    "line_end": pending[-1][1],
                    "text": "\n\n".join(b[2] for b in pending),
                }
            )
            pending = []

    for first, last, blk in _blocks(body, kind):
        m = re.match(r"^(#{1,6})\s+(.*?)(\s*\{#[^}]*\})?\s*$", blk.split("\n")[0]) if kind != "code" else None
        if m and blk.count("\n") == 0:
            flush()
            level = len(m.group(1))
            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, m.group(2).strip()))
            pending_heading = " > ".join(h for _, h in heading_stack)
            continue
        size = sum(len(b[2]) for b in pending)
        if pending and size + len(blk) > MAX_CHARS:
            flush()
        if not pending:
            pending_heading = " > ".join(h for _, h in heading_stack)
        pending.append((first, last, blk))
    flush()
    return chunks


# ----------------------------------------------------------------------------- database
def connect(db: Path) -> sqlite3.Connection:
    db.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db, timeout=30)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=30000")
    con.execute("CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT)")
    row = con.execute("SELECT value FROM meta WHERE key='schema'").fetchone()
    if row and row[0] != SCHEMA_VERSION:
        con.executescript("DROP TABLE IF EXISTS files; DROP TABLE IF EXISTS chunks;")
    con.execute("INSERT OR REPLACE INTO meta VALUES('schema', ?)", (SCHEMA_VERSION,))
    con.execute(
        "CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, kind TEXT, sha TEXT, mtime_ns INTEGER, size INTEGER)"
    )
    con.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5("
        "text, path UNINDEXED, kind UNINDEXED, heading UNINDEXED, line_start UNINDEXED, line_end UNINDEXED,"
        " tokenize='porter unicode61')"
    )
    return con


def discover(root: Path) -> dict[str, str]:
    """relative path -> kind, for every file that belongs in the corpus."""
    found: dict[str, str] = {}
    for pattern, kind in SOURCES:
        for p in sorted(root.glob(pattern)):
            if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_PARTS):
                found.setdefault(p.relative_to(root).as_posix(), kind)
    return found


def refresh(root: Path = REPO_ROOT, db: Path = DEFAULT_DB) -> dict[str, int]:
    """Add new, replace changed, prune deleted. Returns counts."""
    con = connect(db)
    stats = {"added": 0, "updated": 0, "pruned": 0, "unchanged": 0}
    wanted = discover(root)
    known = {r[0]: r for r in con.execute("SELECT path, kind, sha, mtime_ns, size FROM files")}
    with con:
        for path in set(known) - set(wanted):  # deleted or renamed away
            con.execute("DELETE FROM chunks WHERE path=?", (path,))
            con.execute("DELETE FROM files WHERE path=?", (path,))
            stats["pruned"] += 1
        for rel, kind in wanted.items():
            p = root / rel
            st = p.stat()
            old = known.get(rel)
            if old and old[3] == st.st_mtime_ns and old[4] == st.st_size and old[1] == kind:
                stats["unchanged"] += 1
                continue
            data = p.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            if old and old[2] == sha and old[1] == kind:
                con.execute("UPDATE files SET mtime_ns=?, size=? WHERE path=?", (st.st_mtime_ns, st.st_size, rel))
                stats["unchanged"] += 1
                continue
            con.execute("DELETE FROM chunks WHERE path=?", (rel,))
            for c in chunk_file(rel, data.decode("utf-8", errors="replace"), kind):
                con.execute(
                    "INSERT INTO chunks(text, path, kind, heading, line_start, line_end) VALUES (?,?,?,?,?,?)",
                    (c["text"], rel, kind, c["heading"], c["line_start"], c["line_end"]),
                )
            con.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?,?)", (rel, kind, sha, st.st_mtime_ns, st.st_size))
            stats["updated" if old else "added"] += 1
    con.close()
    return stats


# ----------------------------------------------------------------------------- search
_STOP = set(
    "a an the of to in on at by for from with and or but not no is are was were be been being it its this that these "
    "those as if then than so such which who whom what when where why how do does did can could should would will may "
    "might we our us you your i he she they them their there here also into over under between within about only more "
    "most some any each every other same one two".split()
)


def build_query(query: str) -> str:
    """Disjunctive FTS5 query. Quoted phrases are kept whole; other words lose stopwords."""
    q = query.replace("\x00", "")
    terms: list[str] = []
    seen: set[str] = set()
    for m in re.finditer(r'"([^"]*)"', q):
        words = re.findall(r"\w+", m.group(1))
        if words:
            t = '"' + " ".join(words) + '"'
            if t.lower() not in seen:
                terms.append(t)
                seen.add(t.lower())
    rest = re.sub(r'"[^"]*"', " ", q)
    for w in re.findall(r"\w+", rest):
        if w.lower() in _STOP or len(w) < 2:
            continue
        t = f'"{w}"'
        if t.lower() not in seen:
            terms.append(t)
            seen.add(t.lower())
    return " OR ".join(terms)


def search(
    query: str,
    top_k: int = 5,
    exclude: list[str] | None = None,
    kinds: list[str] | None = None,
    root: Path = REPO_ROOT,
    db: Path = DEFAULT_DB,
    do_refresh: bool = True,
) -> list[dict]:
    """BM25 hits over the book corpus. `exclude` removes the files under review so a passage
    cannot match itself (an entry ending in '/' excludes a directory)."""
    if do_refresh:
        refresh(root, db)
    fts = build_query(query)
    if not fts:
        return []
    con = connect(db)
    rows = con.execute(
        "SELECT path, kind, heading, line_start, line_end, text, -bm25(chunks) AS score "
        "FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks) LIMIT ?",
        (fts, max(top_k * 6, 50)),
    ).fetchall()
    con.close()
    ex = exclude or []
    hits = []
    for path, kind, heading, ls, le, text, score in rows:
        if any(path == e or (e.endswith("/") and path.startswith(e)) for e in ex):
            continue
        if kinds and kind not in kinds:
            continue
        hits.append(
            {"path": path, "kind": kind, "heading": heading, "line_start": ls, "line_end": le,
             "score": round(score, 3), "text": text}
        )
        if len(hits) >= top_k:
            break
    return hits


# ----------------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("refresh")
    sub.add_parser("stats")
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--top-k", type=int, default=5)
    s.add_argument("--exclude", nargs="*", default=[])
    s.add_argument("--kind", nargs="*", default=None, choices=["prose", "code", "skill", "note"])
    s.add_argument("--json", action="store_true")
    s.add_argument("--no-refresh", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "refresh":
        t = time.time()
        print(json.dumps({**refresh(db=a.db), "seconds": round(time.time() - t, 2)}))
    elif a.cmd == "stats":
        refresh(db=a.db)
        con = connect(a.db)
        for kind, n_files, n_chunks in con.execute(
            "SELECT f.kind, COUNT(DISTINCT f.path), (SELECT COUNT(*) FROM chunks c WHERE c.kind=f.kind) "
            "FROM files f GROUP BY f.kind"
        ):
            print(f"{kind:6} files={n_files:4} chunks={n_chunks}")
    else:
        hits = search(a.query, a.top_k, a.exclude, a.kind, db=a.db, do_refresh=not a.no_refresh)
        if a.json:
            print(json.dumps(hits, indent=2))
        else:
            for h in hits:
                snippet = " ".join(h["text"].split())[:300]
                print(f"[{h['score']}] {h['path']}:{h['line_start']}-{h['line_end']}  ({h['heading']})\n    {snippet}")
            if not hits:
                print("no hits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
