"""Question Q1 of the chapter "One Space or Many?" (section "How Much a Model Disagrees With Itself"): for each family and each word, how
much does the ranking of the whole vocabulary change between two runs that differ only by the random seed, and between two runs
trained on different pieces of the text? How does each change with the frequency of the word and with the size of the text?

The text is enwik9 cleaned (corpus.py), 124 million words, with a fixed vocabulary of its 30,000 most frequent words. At each size
(1,000,000 and 4,250,000 words) there are 4 disjoint pieces of the text (random chunks of 1,000 consecutive words), and on each piece
3 seeds of each family (train_pieces.py), so 12 runs per family and size. Two kinds of pair of runs are compared:
  * seed: the same piece, two different seeds (4 pieces x 3 pairs of seeds = 12 pairs);
  * piece: two different pieces, seeds that differ (6 pairs of pieces x 3 = 18 pairs). It contains the seed too, so the part due to the
    text is read as the difference between the two kinds.

The measure (fixed here, before any number is read). For a query word w and a run, rank the 30,000-word vocabulary (w excluded) by the
cosine to w. The agreement of two runs on w is the Pearson correlation of their log-ranks, ln r_a(v) against ln r_b(v), over the 29,999
other words v. It is 1 for identical rankings and about 0 for unrelated ones. The log makes the top of the ranking weigh more: ranks 1
and 3 differ by ln 3 = 1.10 and ranks 5,001 and 5,003 by 0.0004. (It is not the Spearman correlation of the log-ranks: Spearman is
invariant to a monotone transform and would weigh every rank alike.) The second quantity is how far two runs put one neighbour v of w:
the mean absolute difference of its ln rank between two runs, shown as the factor exp(.) between its two ranks, against its mean rank.
The overlap of the five nearest neighbours is printed too, to connect with the first run of the chapter on arrangement.

Queries: 300 words drawn once at random in each of the ten frequency bands (equal slices of 3,000 words of the vocabulary sorted by its
frequency in the whole text; band 0 the rarest), seed 0. Uncertainty: the bootstrap 95% interval over the query words (another sample
of words) and, for the pairs of runs, the range of the mean of a band over the pairs (another piece, another seed). GloVe is left out:
its runs reach a SimLex-999 correlation of 0.09 against 0.27 for PPMI-SVD and SGNS on text8, a failed run (checked below).

Expectation (written before the run): PPMI-SVD agrees with itself across seeds more than SGNS does; for both families two pieces agree
less than two seeds of one piece; the agreement rises with the frequency of the query word and with the size of the text, for both
kinds of pair; and runs move the nearest neighbours by a smaller factor than neighbours in the middle of the ranking.

Prints the numbers and a verdict for each part; saves results/floor.json and figures/one_space_or_many/floor_agreement.png and
floor_ranks.png (drawn by floor_figures.py).
"""
from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import numpy as np

import corpus
import floor_figures as figures
import train_pieces
import utils

HERE = Path(__file__).parent
STEM = "floor"
SIZE, BANDS, PER_BAND, K, CHUNK = corpus.VOCAB, 10, 300, 5, 100
FAMILIES = {"PPMI-SVD": "ppmi_svd", "SGNS": "sgns"}
SIZES, PIECES, SEEDS = train_pieces.SIZES, range(train_pieces.PIECES), range(train_pieces.SEEDS)
RANK_BINS = np.linspace(0, np.log(SIZE), 25)  # edges of the bins of the mean ln rank of a neighbour
KINDS = ("seed", "piece")


def band_of(size: int) -> np.ndarray:
    """Band of each word of the vocabulary (sorted by frequency): 0 holds the rarest 3,000, 9 the most frequent."""
    return BANDS - 1 - np.arange(size) * BANDS // size


def load_runs(family: str, size: int) -> dict[tuple[int, int], np.ndarray]:
    """Unit vectors of every run of a family at a size, indexed by (piece, seed)."""
    out = {}
    for piece in PIECES:
        for seed in SEEDS:
            path = train_pieces.OUT / f"{train_pieces.name(family, size, piece, seed)}.npy"
            if not path.exists():
                raise FileNotFoundError(f"{path} is missing: run train_pieces.py first")
            out[(piece, seed)] = utils.unit(np.load(path)).astype(np.float32)
    return out


def pairs_of_runs() -> dict[str, list[tuple[tuple[int, int], tuple[int, int]]]]:
    """The pairs of runs of each kind: the same piece with two seeds, or two pieces with seeds that differ."""
    seed = [((p, a), (p, b)) for p in PIECES for a, b in combinations(SEEDS, 2)]
    piece = [((p, a), (q, (a + 1) % len(SEEDS))) for p, q in combinations(PIECES, 2) for a in SEEDS]
    return {"seed": seed, "piece": piece}


def draw_queries() -> np.ndarray:
    rng = np.random.default_rng(0)
    band = band_of(SIZE)
    return np.concatenate([rng.choice(np.flatnonzero(band == b), PER_BAND, replace=False) for b in range(BANDS)])


def log_ranks(u: np.ndarray, queries: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """ln of the rank (1 = nearest) of every word around each query by cosine, and the top-K neighbours. The query itself is last."""
    sims = u[queries] @ u.T
    sims[np.arange(len(queries)), queries] = -np.inf
    order = np.argsort(-sims, axis=1)
    ranks = np.empty_like(order)
    np.put_along_axis(ranks, order, np.broadcast_to(np.arange(1, SIZE + 1), order.shape), axis=1)
    return np.log(ranks).astype(np.float32), order[:, :K]


def row_correlation(a: np.ndarray, b: np.ndarray, queries: np.ndarray) -> np.ndarray:
    """Pearson correlation of two (queries x vocabulary) arrays row by row, leaving out the query word of each row."""
    keep = np.ones_like(a, dtype=bool)
    keep[np.arange(len(queries)), queries] = False
    n = SIZE - 1
    a = np.where(keep, a - np.where(keep, a, 0.0).sum(1, keepdims=True) / n, 0.0).astype(np.float64)
    b = np.where(keep, b - np.where(keep, b, 0.0).sum(1, keepdims=True) / n, 0.0).astype(np.float64)
    return (a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1))


def rank_movement(lr: dict, pairs: list, queries: np.ndarray, mean_lr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per query, the sum and the number of neighbours of each bin of the mean ln rank, with the mean absolute difference of ln rank
    between the two runs of the pairs (averaged over the pairs). Arrays (queries x bins)."""
    keep = np.ones(mean_lr.shape, dtype=bool)
    keep[np.arange(len(queries)), queries] = False
    diff = np.mean([np.abs(lr[a] - lr[b]) for a, b in pairs], axis=0)
    which = np.digitize(mean_lr, RANK_BINS) - 1
    nb = len(RANK_BINS)
    flat = (np.arange(len(queries))[:, None] * nb + which)[keep]
    sums = np.bincount(flat, weights=diff[keep], minlength=len(queries) * nb).reshape(len(queries), nb)
    counts = np.bincount(flat, minlength=len(queries) * nb).reshape(len(queries), nb)
    return sums, counts


def measure(family: str, size: int, queries: np.ndarray) -> dict:
    """For one family and size: per pair of runs, the agreement and the top-K overlap on each query, and the movement of the ranks."""
    runs = load_runs(family, size)
    pairs = pairs_of_runs()
    agree = {k: [[] for _ in pairs[k]] for k in KINDS}
    overlap = {k: [[] for _ in pairs[k]] for k in KINDS}
    move = {k: [] for k in KINDS}
    for start in range(0, len(queries), CHUNK):
        q = queries[start: start + CHUNK]
        lr, top = {}, {}
        for key, u in runs.items():
            lr[key], top[key] = log_ranks(u, q)
        mean_lr = np.mean(list(lr.values()), axis=0)
        for k in KINDS:
            for i, (a, b) in enumerate(pairs[k]):
                agree[k][i].append(row_correlation(lr[a], lr[b], q))
                overlap[k][i].append(utils.neighbour_overlap(top[a], top[b]))
            move[k].append(rank_movement(lr, pairs[k], q, mean_lr))
        print(f"    {family} {size:,}: {min(start + CHUNK, len(queries))}/{len(queries)} queries", flush=True)
    cat = lambda d: {k: np.array([np.concatenate(p) for p in v]) for k, v in d.items()}  # noqa: E731
    return {"agree": cat(agree), "overlap": cat(overlap),
            "move": {k: (np.concatenate([m[0] for m in v]), np.concatenate([m[1] for m in v])) for k, v in move.items()}}


def per_band(values: np.ndarray, band: np.ndarray) -> list[dict]:
    """`values` is (pairs of runs x queries). Per band: the mean over pairs and queries with its bootstrap 95% interval over the
    queries, and the minimum and maximum over the pairs of the mean of the band."""
    rows = []
    for b in range(BANDS):
        m = band == b
        mean, low, high = utils.bootstrap_mean(values[:, m].mean(0))
        per_pair = values[:, m].mean(1)
        rows.append({"band": b, "mean": mean, "ci": [low, high], "min": float(per_pair.min()), "max": float(per_pair.max())})
    return rows


def movement_curve(sums: np.ndarray, counts: np.ndarray, resamples: int = 200) -> dict:
    """Mean absolute difference of ln rank in each bin of the mean ln rank, with the bootstrap 95% interval over the queries."""
    rng = np.random.default_rng(0)
    mean = sums.sum(0) / np.maximum(counts.sum(0), 1)
    boots = []
    for _ in range(resamples):
        i = rng.integers(0, len(sums), len(sums))
        boots.append(sums[i].sum(0) / np.maximum(counts[i].sum(0), 1))
    low, high = np.percentile(boots, [2.5, 97.5], axis=0)
    centre = np.exp((RANK_BINS[:-1] + RANK_BINS[1:]) / 2)
    return {"rank": centre.tolist(), "mean": mean[:-1].tolist(), "ci": [low[:-1].tolist(), high[:-1].tolist()],
            "words": counts.sum(0)[:-1].tolist()}


def check_glove() -> None:
    """The reason GloVe is left out: its SimLex-999 correlation on text8, next to the two spaces that are used."""
    vocab, index, _ = utils.load_vocab()
    simlex = utils.load_simlex()
    for name in ("ppmi_svd_s0", "sgns_s0", "glove_s0"):
        score, kept = utils.pair_scores(np.load(utils.SPACES / f"{name}.npy"), index, simlex)
        judge = np.array([simlex[i][2] for i in kept])
        print(f"  {name:12s} SimLex-999 rho = {utils.spearmanr(score, judge).statistic:.3f} on {len(kept)} pairs")


def main() -> None:
    print("GloVe check (text8):")
    check_glove()
    queries = draw_queries()
    band = np.repeat(np.arange(BANDS), PER_BAND)
    vocab, counts = corpus.load_vocab()
    print(f"{len(queries)} query words ({PER_BAND} per band) of a vocabulary of {SIZE:,}; the rarest word has {counts[-1]:,} occurrences in "
          f"{counts.sum():,} (the whole text), so about {counts[-1] * SIZES[0] / counts.sum():.0f} in a piece of {SIZES[0]:,}")
    results = {"queries_per_band": PER_BAND, "sizes": list(SIZES), "pieces": len(PIECES), "seeds": len(SEEDS), "agreement": {},
               "overlap5": {}, "movement": {}}
    for family, stem in FAMILIES.items():
        for size in SIZES:
            m = measure(stem, size, queries)
            key = f"{family}|{size}"
            results["agreement"][key] = {k: per_band(m["agree"][k], band) for k in KINDS}
            results["overlap5"][key] = {k: per_band(m["overlap"][k], band) for k in KINDS}
            results["movement"][key] = {k: movement_curve(*m["move"][k]) for k in KINDS}
            report(family, size, results, m)
    verdict(results)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / f"{STEM}.json").write_text(json.dumps(results, indent=1, sort_keys=True))
    figures.agreement(results, FAMILIES, SIZES)
    figures.ranks(results, FAMILIES, SIZES)


def report(family: str, size: int, results: dict, m: dict) -> None:
    key = f"{family}|{size}"
    print(f"\n{family}, pieces of {size:,} words: agreement (Pearson of log-ranks) by band [95% interval over words] and range over pairs")
    print("  band   seed: agreement            range over pairs    piece: agreement           range over pairs    top-5 overlap seed / piece")
    for s, p, so, po in zip(results["agreement"][key]["seed"], results["agreement"][key]["piece"], results["overlap5"][key]["seed"],
                            results["overlap5"][key]["piece"]):
        print(f"  {s['band']:>4}   {s['mean']:.3f} [{s['ci'][0]:.3f}, {s['ci'][1]:.3f}]   {s['min']:.3f}-{s['max']:.3f}"
              f"      {p['mean']:.3f} [{p['ci'][0]:.3f}, {p['ci'][1]:.3f}]   {p['min']:.3f}-{p['max']:.3f}"
              f"      {100 * so['mean']:.1f}% / {100 * po['mean']:.1f}%")
    print(f"  all queries: seed {m['agree']['seed'].mean():.3f}, piece {m['agree']['piece'].mean():.3f}; top-5 overlap "
          f"{100 * m['overlap']['seed'].mean():.1f}% and {100 * m['overlap']['piece'].mean():.1f}%")
    print("  factor between the ranks of one neighbour in two runs, by its mean rank [95% interval over words]:")
    for k in KINDS:
        c = results["movement"][key][k]
        cells = [f"rank {c['rank'][i]:>7,.0f}: x{np.exp(c['mean'][i]):.1f} [{np.exp(c['ci'][0][i]):.1f}, {np.exp(c['ci'][1][i]):.1f}]"
                 for i in (0, 4, 8, 12, 16, 20)]
        print(f"    {k:5s} " + "  ".join(cells))


def overall(results: dict, metric: str, key: str, kind: str) -> float:
    return float(np.mean([r["mean"] for r in results[metric][key][kind]]))


def verdict(results: dict) -> None:
    """The claims of the section, asserted against the numbers."""
    small, large = SIZES
    for size in SIZES:
        assert overall(results, "agreement", f"PPMI-SVD|{size}", "seed") > overall(results, "agreement", f"SGNS|{size}", "seed"), \
            "PPMI-SVD should be the more stable family across seeds"
    for family in FAMILIES:
        for size in SIZES:
            key = f"{family}|{size}"
            assert overall(results, "agreement", key, "piece") < overall(results, "agreement", key, "seed"), \
                f"{key}: two pieces should agree less than two seeds"
            for kind in KINDS:
                rows = results["agreement"][key][kind]
                assert rows[-1]["mean"] > rows[0]["mean"], f"{key} {kind}: agreement should rise with frequency"
                curve = np.array(results["movement"][key][kind]["mean"])
                assert curve[0] < curve.max(), f"{key} {kind}: the nearest neighbours should move less than the middle of the ranking"
        for kind in KINDS:
            assert (overall(results, "agreement", f"{family}|{large}", kind) > overall(results, "agreement", f"{family}|{small}", kind)), \
                f"{family} {kind}: agreement should rise with the size of the text"
    print("\nverdict: all the expectations hold")


if __name__ == "__main__":
    main()
