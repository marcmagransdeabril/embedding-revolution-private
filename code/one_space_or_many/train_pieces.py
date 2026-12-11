# SKELETON: a training step of hours that keeps its spaces in `.cache/`; `make test-code` skips it, floor.py reads what it made.
"""Train the spaces of the section "How Much a Model Disagrees With Itself": PPMI-SVD and SGNS ($d=100$, window 5, the settings of the
chapter "Meaning as Likeness") on disjoint pieces of enwik9 (corpus.py), at the sizes 1/128, 1/64, ... 1 of the text (1/4, 1/2 and the
whole text need a streaming version of the training, since their pairs of words do not fit in memory), with several seeds on each piece.

For each fraction there are min(4, divisor) disjoint pieces of the text, and on each piece 3 seeds (2 from 1/16 on, where a run takes
longer). Two runs on the same piece differ only by the seed, and two runs on different pieces differ by the text (and by the seed). A
space already in the cache is not trained again. Run: `python train_pieces.py [divisor ...]`, the smaller pieces first.
"""
from __future__ import annotations

import sys
import time

import numpy as np

import corpus
import utils

DIM, WINDOW = 100, 5
DIVISORS = (128, 64, 32, 16, 8, 4, 2, 1)
OUT = corpus.CACHE / "spaces"


def pieces(divisor: int) -> int:
    return min(4, divisor)


def seeds(divisor: int) -> int:
    return 3 if divisor >= 32 else 2


def name(family: str, divisor: int, piece: int, seed: int) -> str:
    return f"{family}_1of{divisor}_p{piece}_s{seed}"


def main() -> None:
    chosen = [int(a) for a in sys.argv[1:]] or DIVISORS
    OUT.mkdir(parents=True, exist_ok=True)
    models = utils.spaces()
    for divisor in chosen:
        size = corpus.size_of(divisor)
        for piece in range(pieces(divisor)):
            todo = [(f, s) for s in range(seeds(divisor)) for f in ("ppmi_svd", "sgns")
                    if not (OUT / f"{name(f, divisor, piece, s)}.npy").exists()]
            if not todo:
                continue
            ids = corpus.piece(size, piece)
            counts = np.maximum(np.bincount(ids[ids >= 0], minlength=corpus.VOCAB), 1).astype(np.float64)
            ppmi = None
            for family, seed in todo:
                t = time.time()
                if family == "ppmi_svd":
                    ppmi = ppmi if ppmi is not None else utils.ppmi(utils.cooccurrence(ids, corpus.VOCAB, WINDOW))
                    emb = models.ppmi_svd(ppmi, DIM, seed)
                else:
                    emb, _ = models.sgns(ids, counts, DIM, seed)
                np.save(OUT / f"{name(family, divisor, piece, seed)}.npy", emb.astype(np.float32))
                print(f"{name(family, divisor, piece, seed)} ({size:,} words): {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
