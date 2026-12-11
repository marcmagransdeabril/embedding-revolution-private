# SKELETON: a training step of hours (about 3 h on 12 CPU cores) that keeps its spaces in `.cache/`; `make test-code` skips it, floor.py reads what it made.
"""Train the spaces of the section "How Much a Model Disagrees With Itself": PPMI-SVD and SGNS ($d=100$, window 5, the settings of the
chapter "Meaning as Likeness") on disjoint pieces of enwik9 (corpus.py), at two sizes, with several seeds on each piece.

For each size (1,000,000 and 4,250,000 words; the text of the previous chapter, text8, has 17,000,000) there are PIECES disjoint pieces of the text, and on each
piece SEEDS runs of each family. Two runs on the same piece differ only by the seed, and two runs on different pieces differ by the text
(and by the seed). A space already in the cache is not trained again. Run: `python train_pieces.py [size_in_words ...]`.
"""
from __future__ import annotations

import sys
import time

import numpy as np

import corpus
import utils

DIM, WINDOW = 100, 5
SIZES = (1_000_000, 4_250_000)
PIECES, SEEDS = 4, 3
OUT = corpus.CACHE / "spaces"


def name(family: str, size: int, piece: int, seed: int) -> str:
    return f"{family}_{size // 1000}k_p{piece}_s{seed}"


def main() -> None:
    sizes = [int(a) for a in sys.argv[1:]] or SIZES
    OUT.mkdir(parents=True, exist_ok=True)
    models = utils.spaces()
    for size in sizes:
        for piece in range(PIECES):
            todo = [(f, s) for s in range(SEEDS) for f in ("ppmi_svd", "sgns") if not (OUT / f"{name(f, size, piece, s)}.npy").exists()]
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
                np.save(OUT / f"{name(family, size, piece, seed)}.npy", emb.astype(np.float32))
                print(f"{name(family, size, piece, seed)}: {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
