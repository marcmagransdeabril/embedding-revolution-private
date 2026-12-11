# SKELETON: prepares the enwik9 text once (about 15 minutes, 1 GB of disk); it is a data step and not a claim of the chapter, so `make test-code` skips it.
"""The text of the chapter "One Space or Many?": enwik9 (the first 10^9 bytes of the English Wikipedia dump of 2006), cleaned by the
script of Matt Mahoney that made text8 (the first 10^8 bytes of the same cleaned file, fil9, are text8). fil9 has about 124 million words.

Steps (each is skipped if its file exists): download enwik9.zip (SHA-256 pinned), write Mahoney's wikifil.pl (public domain, Appendix A of
http://mattmahoney.net/dc/textdata.html) from the page, clean the text, count the words, keep the 30,000 most frequent (the vocabulary is
that of the whole of fil9 and stays fixed for every piece of it), and save the text as indices. Checks that the cleaned file has the MD5
that the page gives for fil9, and that its first 10^8 bytes are text8.

`piece(size, index)` gives a piece of the text: the text is cut in chunks of 1,000 consecutive words, the chunks are shuffled once with
a fixed seed, and piece `index` of `size` words is the next `size / 1000` chunks, so that the pieces of one size are disjoint and each
is a sample of the whole of the dump (a piece is not a stretch of the dump, so a change of topic along the dump is not part of what
differs between pieces).
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

CACHE = Path(__file__).parent / ".cache"
URL = "https://mattmahoney.net/dc/enwik9.zip"
PAGE = "https://mattmahoney.net/dc/textdata.html"
ZIP_SHA256 = "99cdb5ac84392252d3f0912ccedd195bc95bd80cbef3b0cdf2eee4ad9a3b7a51"
FIL9_MD5 = "2754e1cfcc34288745cd23272d976384"
TEXT8_MD5 = "3bea1919949baf155f99411df5fada7e"
VOCAB = 30_000
CHUNK_WORDS = 1_000


def md5_of(path: Path, limit: int | None = None) -> str:
    h, left = hashlib.md5(), limit
    with open(path, "rb") as f:
        while block := f.read(1 << 24 if left is None else min(1 << 24, left)):
            h.update(block)
            if left is not None:
                left -= len(block)
                if left <= 0:
                    break
    return h.hexdigest()


def download() -> Path:
    path = CACHE / "enwik9.zip"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print("enwik9.zip sha256", digest)
    assert not ZIP_SHA256 or digest == ZIP_SHA256, "enwik9.zip is not the pinned file"
    return path


def wikifil() -> Path:
    """The cleaning program, cut from the HTML page where its author published it."""
    path = CACHE / "wikifil.pl"
    if not path.exists():
        page = urllib.request.urlopen(PAGE).read().decode("latin-1")
        code = re.search(r"<pre>\s*(#!/usr/bin/perl.*?)</pre>", page, re.S).group(1)
        path.write_text(html.unescape(code))
    return path


def clean() -> Path:
    fil9 = CACHE / "fil9"
    if not fil9.exists():
        with zipfile.ZipFile(download()) as z:
            z.extract("enwik9", CACHE)
        with open(fil9, "w") as out:
            subprocess.run(["perl", str(wikifil()), str(CACHE / "enwik9")], stdout=out, check=True)
        (CACHE / "enwik9").unlink()
    assert md5_of(fil9) == FIL9_MD5, "the cleaned text is not fil9"
    assert md5_of(fil9, 10 ** 8) == TEXT8_MD5, "the first 10^8 bytes are not text8"
    return fil9


def words_of(path: Path, block: int = 1 << 23):
    """The words of a text file, read in blocks (never splits a word)."""
    rest = ""
    with open(path) as f:
        while text := f.read(block):
            parts = (rest + text).split(" ")
            rest = parts.pop()
            yield [w for w in parts if w]
    if rest:
        yield [rest.strip()]


def build() -> None:
    fil9 = clean()
    counts = Counter()
    for words in words_of(fil9):
        counts.update(words)
    vocab = [w for w, _ in counts.most_common(VOCAB)]
    index = {w: i for i, w in enumerate(vocab)}
    total = sum(counts.values())
    ids = np.empty(total, dtype=np.int16)
    n = 0
    for words in words_of(fil9):
        ids[n: n + len(words)] = np.fromiter((index.get(w, -1) for w in words), dtype=np.int16, count=len(words))
        n += len(words)
    assert n == total
    np.save(CACHE / "ids.npy", ids)
    (CACHE / "vocab.json").write_text(json.dumps(vocab))
    print(f"fil9: {total:,} words, vocabulary of {VOCAB:,} words covering {np.mean(ids >= 0):.1%} of them; the rarest has "
          f"{counts[vocab[-1]]:,} occurrences")


def load_vocab() -> tuple[list[str], np.ndarray]:
    """The vocabulary (by decreasing frequency in the whole text) and the counts of its words in the whole text."""
    vocab = json.loads((CACHE / "vocab.json").read_text())
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    return vocab, np.bincount(np.asarray(ids[ids >= 0]), minlength=VOCAB)


def size_of(divisor: int) -> int:
    """Words in 1/`divisor` of the text (a multiple of 1,000)."""
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    return (len(ids) // CHUNK_WORDS // divisor) * CHUNK_WORDS


def piece(size: int, index: int) -> np.ndarray:
    """Indices of the words of the piece number `index` of `size` words (a multiple of 1,000) of the text; -1 is a word out of the vocabulary."""
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    chunks = len(ids) // CHUNK_WORDS
    order = np.random.default_rng(0).permutation(chunks)
    n = size // CHUNK_WORDS
    assert (index + 1) * n <= chunks, "the text has no room for that many pieces of that size"
    chosen = np.sort(order[index * n: (index + 1) * n])
    return np.concatenate([np.asarray(ids[c * CHUNK_WORDS: (c + 1) * CHUNK_WORDS]) for c in chosen]).astype(np.int32)


if __name__ == "__main__":
    if not (CACHE / "ids.npy").exists():
        build()
