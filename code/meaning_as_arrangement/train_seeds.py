"""train the seeds that the chapter cache lacks (SGNS s1, s2; PPMI-SVD s2; GloVe s1, s2), same settings as train_spaces.py.

New spaces go to code/meaning_as_arrangement/.cache/spaces/ (the chapter cache is only read). Run from anywhere:
  .venv/bin/python code/meaning_as_arrangement/train_seeds.py [sgns|glove|ppmi_svd ...]
"""
import sys
import time
from pathlib import Path

import numpy as np
from scipy import sparse

CODE = Path(__file__).resolve().parents[1] / "meaning_as_likeness"
sys.path.insert(0, str(CODE))
import spaces  # noqa: E402
import utils  # noqa: E402

SIZE, DIM, WINDOW = 30_000, 100, 5
OUT = Path(__file__).parent / ".cache" / "spaces"


def have(name: str) -> bool:
    return (OUT / f"{name}.npy").exists() or (utils.SPACES / f"{name}.npy").exists()


def main() -> None:
    which = set(sys.argv[1:]) or {"ppmi_svd", "glove", "sgns"}
    OUT.mkdir(parents=True, exist_ok=True)
    words = utils.load_text8()
    _, ids = utils.build_vocab(words, SIZE)
    counts = np.load(utils.cached("counts", "npy"))
    cooc = ppmi = None
    for seed in (1, 2):
        for kind in ("ppmi_svd", "glove", "sgns"):
            name = f"{kind}_s{seed}"
            if kind not in which or have(name):
                continue
            t = time.time()
            if kind == "ppmi_svd":
                ppmi = ppmi if ppmi is not None else sparse.load_npz(utils.cached("ppmi_full", "npz")).tocsr()
                emb = spaces.ppmi_svd(ppmi, DIM, seed)
            elif kind == "glove":
                cooc = cooc if cooc is not None else utils.cooccurrence(ids, SIZE, WINDOW)
                emb = spaces.glove(cooc, DIM, seed)
            else:
                emb, _ = spaces.sgns(ids, counts, DIM, seed)
            np.save(OUT / f"{name}.npy", emb.astype(np.float32))
            print(f"{name}: trained in {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
