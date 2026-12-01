"""how much do the nearest neighbours and the cosines of a space change with the seed, compared with a change of model?

For each model (PPMI-SVD, SGNS, GloVe) every pair of available seeds is compared (within), and every pair of seeds of two different
models (between). Per frequency band (the bands of gallery.py, band 0 the rarest):
  * top-5 overlap of the neighbours of every word: mean over words with a bootstrap 95% interval over words (another vocabulary),
    and the minimum and maximum over the seed pairs (another draw);
and over all words:
  * the Spearman correlation of the cosines of 200,000 random pairs (rotation invariant), with a bootstrap interval over pairs.
Prints tables and saves code/meaning_as_arrangement/seed_overlap.json.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parents[1] / "meaning_as_likeness"
sys.path.insert(0, str(CODE))
import utils  # noqa: E402

HERE = Path(__file__).parent
SIZE, BANDS, K, PAIRS = 30_000, 10, 5, 200_000
MODELS = ["ppmi_svd", "sgns", "glove"]


def load(name: str) -> np.ndarray | None:
    for folder in (HERE / ".cache" / "spaces", utils.SPACES):
        if (folder / f"{name}.npy").exists():
            return np.load(folder / f"{name}.npy")
    return None


def band_of(size: int) -> np.ndarray:
    return BANDS - 1 - np.arange(size) * BANDS // size


def cosines(emb: np.ndarray, pairs: np.ndarray) -> np.ndarray:
    u = utils.unit(emb)
    return np.einsum("ij,ij->i", u[pairs[:, 0]], u[pairs[:, 1]])


def main() -> None:
    spaces = {f"{m}_s{s}": e for m in MODELS for s in range(3) if (e := load(f"{m}_s{s}")) is not None}
    print("spaces:", ", ".join(spaces))
    everyone = np.arange(SIZE)
    nbr = {n: utils.nearest(e, everyone, K) for n, e in spaces.items()}
    rng = np.random.default_rng(0)
    pairs = rng.integers(0, SIZE, (PAIRS, 2))
    pairs = pairs[pairs[:, 0] != pairs[:, 1]]
    cos = {n: cosines(e, pairs) for n, e in spaces.items()}
    band = band_of(SIZE)

    def kind(a: str, b: str) -> str:
        ma, mb = a.rsplit("_s", 1)[0], b.rsplit("_s", 1)[0]
        return f"within {ma}" if ma == mb else f"between {'/'.join(sorted([ma, mb]))}"

    groups: dict[str, list[tuple[str, str]]] = {}
    for a, b in combinations(spaces, 2):
        groups.setdefault(kind(a, b), []).append((a, b))

    results = {}
    for g, items in groups.items():
        per_word = np.array([utils.neighbour_overlap(nbr[a], nbr[b]) for a, b in items])  # (comparisons, words)
        rho = [float(utils.spearmanr(cos[a], cos[b]).statistic) for a, b in items]
        rows = []
        for b in range(BANDS):
            m = band == b
            mean, low, high = utils.bootstrap_mean(per_word[:, m].mean(0))
            per_cmp = per_word[:, m].mean(1)
            rows.append({"band": b, "mean": mean, "ci": [low, high], "seed_min": float(per_cmp.min()), "seed_max": float(per_cmp.max())})
        results[g] = {"comparisons": [f"{a} vs {b}" for a, b in items], "bands": rows, "spearman_cosines": rho,
                      "overall_overlap": float(per_word.mean())}
        print(f"\n{g}  ({len(items)} comparison(s): {', '.join(f'{a} vs {b}' for a, b in items)})")
        print("  band  overlap % [95% CI over words]   range over seed pairs %")
        for r in rows:
            print(f"  {r['band']:>4}  {100 * r['mean']:5.1f} [{100 * r['ci'][0]:5.1f}, {100 * r['ci'][1]:5.1f}]        "
                  f"{100 * r['seed_min']:5.1f} - {100 * r['seed_max']:5.1f}")
        print(f"  all words: {100 * per_word.mean():.1f}%   Spearman of {len(pairs):,} cosines: "
              + ", ".join(f"{x:.3f}" for x in rho))
    (HERE / "results" / "seed_overlap.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
