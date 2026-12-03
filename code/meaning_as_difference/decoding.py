"""Section "Can We Decode an Embedding Vector, or a Noisy Counterpart?" (Question 2.1).

Decoder: the word whose unit vector has the largest dot product with the query, which is the nearest word by cosine and by Euclidean distance.
Checks, on SGNS and PPMI-SVD of the previous chapter (text8, 30,000 words, d = 100) and on Gaussian vectors of the same size (the null):
  exact:     the vector of every word decodes to its word.
  relative:  the vector plus noise of norm rho = r * delta_i in a uniformly random direction, delta_i = distance to the nearest other word.
  absolute:  the vector plus Gaussian noise of norm about rho = s (each coordinate has sd s / sqrt(d)), the same for every word.
For both noises the accuracy is compared with the union bound of the text, error <= sum_j (1 - Phi(delta_ij sqrt(d) / (2 rho)))
for the relative noise (rho = r delta_i), and sum_j (1 - Phi(delta_ij / (2 sigma))) with sigma = s / sqrt(d) for the absolute noise,
delta_ij = ||u_i - u_j||. Prints the tables and saves results/decoding.json and figures/meaning_as_difference/decoding.png."""
from __future__ import annotations

import json
import sys
from math import sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import ndtr

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "meaning_as_likeness"))
import utils  # noqa: E402

HERE = Path(__file__).parent
FIGURES = HERE.parents[1] / "figures" / "meaning_as_difference"
CHUNK = 1000
R = (0.25, 0.5, 1.0, 1.5, 2.0, 3.0)  # relative noise: norm = r x distance to the nearest other word
S = (0.25, 0.5, 1.0, 1.5, 2.0, 3.0)  # absolute noise: norm of the noise, in units of the norm of a word vector (1)
SPACES = {"SGNS": "sgns_s0", "PPMI-SVD": "ppmi_svd_s0"}
def tail(z: np.ndarray) -> np.ndarray:
    """1 - Phi(z) for the standard normal distribution function Phi."""
    return ndtr(-z)


def decode(q: np.ndarray, u: np.ndarray) -> np.ndarray:
    """The nearest word of each row of q (largest dot product with the unit vectors u)."""
    return np.concatenate([(q[a:a + CHUNK] @ u.T).argmax(1) for a in range(0, len(q), CHUNK)])


def distances(u: np.ndarray, i: slice) -> np.ndarray:
    """Euclidean distances from the words i to every word (a word to itself: infinity)."""
    s = u[i] @ u.T
    d = np.sqrt(np.maximum(2 - 2 * s, 0))
    d[np.arange(d.shape[0]), np.arange(i.start, i.start + d.shape[0])] = np.inf
    return d


def bounds(u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The union bound of the text on the error, mean over words, for every r (relative) and every s (absolute)."""
    d = u.shape[1]
    rel, ab = np.zeros(len(R)), np.zeros(len(S))
    for a in range(0, len(u), CHUNK):
        dist = distances(u, slice(a, a + CHUNK))
        delta = dist.min(1, keepdims=True)
        for k, r in enumerate(R):
            rel[k] += np.minimum(tail(dist * sqrt(d) / (2 * r * delta)).sum(1), 1).sum()
        for k, s in enumerate(S):
            ab[k] += np.minimum(tail(dist * sqrt(d) / (2 * s)).sum(1), 1).sum()
    return rel / len(u), ab / len(u)


def noise_direction(shape: tuple, rng: np.random.Generator) -> np.ndarray:
    e = rng.standard_normal(shape).astype(np.float32)
    return e / np.linalg.norm(e, axis=1, keepdims=True)


def run(name: str, x: np.ndarray, seed: int = 0) -> dict:
    u = utils.unit(x.astype(np.float32))
    n, d = u.shape
    rng = np.random.default_rng(seed)
    ids = np.arange(n)
    delta = np.concatenate([distances(u, slice(a, a + CHUNK)).min(1) for a in range(0, n, CHUNK)])
    out = {"exact": float(np.mean(decode(u, u) == ids)), "delta": [float(np.quantile(delta, p)) for p in (0.01, 0.5)],
           "relative": {}, "absolute": {}}
    for r in R:
        out["relative"][r] = float(np.mean(decode(u + noise_direction(u.shape, rng) * (r * delta)[:, None], u) == ids))
    for s in S:
        out["absolute"][s] = float(np.mean(decode(u + noise_direction(u.shape, rng) * s, u) == ids))
    out["bound_relative"], out["bound_absolute"] = ([float(1 - b) for b in v] for v in bounds(u))
    print(f"\n{name}: exact decoding {out['exact']:.4f}; distance to the nearest other word: 1st percentile {out['delta'][0]:.3f}, "
          f"median {out['delta'][1]:.3f}")
    print("  relative noise r:  " + "  ".join(f"{r}: {a:.4f} (bound {b:.4f})" for (r, a), b in zip(out["relative"].items(), out["bound_relative"])))
    print("  absolute noise s:  " + "  ".join(f"{s}: {a:.4f} (bound {b:.4f})" for (s, a), b in zip(out["absolute"].items(), out["bound_absolute"])))
    return out


def figure(results: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.8), sharey=True)
    for ax, kind, xs, xlabel in ((axes[0], "relative", R, "noise norm / distance to the nearest other word"),
                                 (axes[1], "absolute", S, "noise norm (a word vector has norm 1)")):
        for k, (name, res) in enumerate(results.items()):
            color = f"C{k}"
            ax.plot(xs, list(res[kind].values()), "o-", color=color, ms=3, label=name)
            ax.plot(xs, res[f"bound_{kind}"], "--", color=color, lw=0.8)
        ax.set_xlabel(xlabel, fontsize=7)
        ax.set_xscale("log")
        ax.tick_params(labelsize=6)
    axes[0].set_ylabel("share of words decoded", fontsize=7)
    axes[0].legend(fontsize=6, title="dashed: bound of the text", title_fontsize=6)
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "decoding.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    results = {name: run(name, utils.load_space(stem)) for name, stem in SPACES.items()}
    results["Gaussian"] = run("Gaussian vectors (null)", np.random.default_rng(1).standard_normal((30_000, 100)))
    for name, res in results.items():
        assert res["exact"] == 1.0, f"two words share a vector in {name}"
        assert all(a == 1.0 for r, a in res["relative"].items() if r < 0.5), name  # the guarantee of the triangle inequality
        for kind in ("relative", "absolute"):  # the union bound holds, up to the sampling error of one draw (sd < 0.003)
            assert all(a >= b - 0.01 for a, b in zip(res[kind].values(), res[f"bound_{kind}"])), (name, kind)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "decoding.json").write_text(json.dumps(results, indent=1))
    figure(results)


if __name__ == "__main__":
    main()
