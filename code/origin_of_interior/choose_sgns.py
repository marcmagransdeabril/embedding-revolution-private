"""Best d and k of SGNS on the toy corpus, by the criterion of choose_dimension.py: the mean cosine of the three related pairs minus the mean cosine of the four unrelated pairs of tbl-nnlm-cosines, on the rows of E (an undefined cosine counted as 0), over five seeds. SGNS is trained on the expected loss of all pairs, as in prediction_toy_sgns.py. The seven pairs are used both to choose d and k and to report them, so this is a choice on the pairs shown, not on unseen data."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, ".")
from utils import TOY_CORPUS, bootstrap_interval, cooccurrence, cosine

PAIRS = [("dawn", "dusk"), ("king", "queen"), ("dawn", "king"), ("dawn", "xqzv"), ("breaks", "falls"), ("the", "dawn"), ("the", "xqzv")]
REL, UNREL = [0, 1, 4], [2, 3, 5, 6]
D_GRID, K_GRID, SEEDS, STEPS = [1, 2, 3, 4, 5, 6, 8, 10, 12, 16], [1, 2, 5, 10], range(5), 30_000

vocab, counts = cooccurrence([line.split() for line in TOY_CORPUS], window=1)
index = {w: i for i, w in enumerate(vocab)}
p_c = counts.sum(1) / counts.sum()


def score(cs) -> float:
    cs = np.nan_to_num(np.asarray(cs))
    return cs[REL].mean() - cs[UNREL].mean()


def run(job: tuple[int, int, int]) -> list[float]:
    d, k, seed = job
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    c = torch.tensor(counts)
    noise = torch.tensor(k * np.outer(counts.sum(1), p_c))
    e = (0.1 * torch.randn(len(vocab), d, dtype=torch.float64)).requires_grad_()
    u = (0.1 * torch.randn(len(vocab), d, dtype=torch.float64)).requires_grad_()
    opt = torch.optim.Adam([e, u], lr=0.01)
    for _ in range(STEPS):
        opt.zero_grad()
        x = e @ u.T
        (-(c * F.logsigmoid(x)).sum() - (noise * F.logsigmoid(-x)).sum()).backward()
        opt.step()
    e = e.detach().numpy()
    def cos(a, b):
        x, y = e[index[a]], e[index[b]]
        return 0.0 if min(np.linalg.norm(x), np.linalg.norm(y)) < 1e-8 else cosine(x, y)
    return [cos(a, b) for a, b in PAIRS]


if __name__ == "__main__":
    jobs = [(d, k, s) for d in D_GRID for k in K_GRID for s in SEEDS]
    with ProcessPoolExecutor(12) as pool:
        res = dict(zip(jobs, pool.map(run, jobs)))
    print("score (mean over five seeds) by d (rows) and k (columns)", K_GRID)
    best = None
    for d in D_GRID:
        row = [np.mean([score(res[(d, k, s)]) for s in SEEDS]) for k in K_GRID]
        print(d, " ".join(f"{x:6.3f}" for x in row))
        for k, x in zip(K_GRID, row):
            # d = 1 is in the table but not in the choice: every cosine of 1-D vectors is +1 or -1, so it wins by the signs alone.
            if d >= 2 and (best is None or x > best[0]):
                best = (x, d, k)
    _, d, k = best
    np.save("/tmp/sgns_sweep.npy", np.array([[[res[(dd, kk, s)] for s in SEEDS] for kk in K_GRID] for dd in D_GRID]))
    print(f"\nbest: d={d}, k={k}")
    a = np.array([res[(d, k, s)] for s in SEEDS])
    m, lo, hi = bootstrap_interval(a)
    print(" | ".join(f"{m[j]:.2f} [{lo[j]:.2f}, {hi[j]:.2f}]" for j in range(len(PAIRS))))
    m, lo, hi = bootstrap_interval(np.array([score(res[(d, k, s)]) for s in SEEDS]))
    print(f"score {m:.3f} [{lo:.3f}, {hi:.3f}]")
    for k2 in K_GRID:
        print(f"k={k2}, d={d}: score {np.mean([score(res[(d, k2, s)]) for s in SEEDS]):.3f}")
