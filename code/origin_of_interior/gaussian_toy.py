"""A word as a distribution, the same Word2Gauss on the two toy corpora: the thirteen sentences of the sky and the court (no hierarchy) and the twelve of the animals (a hierarchy).

Prints, for each corpus, the width of every word, its frequency and its number of distinct contexts, the Spearman correlation of the width with each of the two, and the two KL divergences
of chosen pairs. Reuses the training of `gaussian_world_large.py` (hinge loss, expected likelihood kernel, separate context Gaussians, window of one word on each side)."""
import numpy as np

from gaussian_world_large import Config, kl, train
from utils import HIERARCHY_WORLD, TOY_CORPUS, bootstrap_interval, cooccurrence

SEEDS = 5
CFG = Config("el", d=5, shared=False)
PAIRS = {"sky and court": [("dawn", "dusk"), ("king", "queen"), ("the", "dawn"), ("breaks", "falls")],
         "animals": [("animal", "cat"), ("animal", "dog"), ("animal", "bird"), ("cat", "dog")]}


def spearman(x, y):
    ranks = lambda v: np.argsort(np.argsort(v))
    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])


def report(name: str, sents: list[str], pairs):
    (mu, var), _, vocab, idx, freq = train(sents, CFG, SEEDS)
    _, counts = cooccurrence([s.split() for s in sents], window=1)
    types = (counts > 0).sum(1).astype(float)
    logw = var.log().mean(2).numpy()  # (seeds, V): mean log-variance of the coordinates
    print(f"\n== {name}: {len(sents)} sentences, {len(vocab)} words, d={CFG.d}, {SEEDS} seeds")
    order = np.argsort(-logw.mean(0))
    print(f"{'word':8s} {'freq':>5s} {'contexts':>8s} {'variance of a coordinate (mean [min, max])':>45s}")
    for i in order:
        w = np.exp(logw[:, i])
        print(f"{vocab[i]:8s} {int(freq[i]):5d} {int(types[i]):8d} {w.mean():20.2f} [{w.min():.2f}, {w.max():.2f}]")
    for label, ref in [("frequency", freq), ("number of contexts", types)]:
        rho = np.array([spearman(logw[s], ref) for s in range(SEEDS)])
        m, lo, hi = bootstrap_interval(rho)
        print(f"Spearman(log-width, {label}) = {float(m):+.2f} [{float(lo):+.2f}, {float(hi):+.2f}]")
    print("KL(first || second) and KL(second || first), mean over seeds [min, max]")
    for a, b in pairs:
        i, j = idx[a], idx[b]
        ab = np.array([float(kl(mu[s, i], var[s, i], mu[s, j], var[s, j])) for s in range(SEEDS)])
        ba = np.array([float(kl(mu[s, j], var[s, j], mu[s, i], var[s, i])) for s in range(SEEDS)])
        print(f"  {a}-{b}: {ab.mean():.2f} [{ab.min():.2f}, {ab.max():.2f}]   {ba.mean():.2f} [{ba.min():.2f}, {ba.max():.2f}]")


if __name__ == "__main__":
    report("sky and court", TOY_CORPUS, PAIRS["sky and court"])
    report("animals", HIERARCHY_WORLD, PAIRS["animals"])
