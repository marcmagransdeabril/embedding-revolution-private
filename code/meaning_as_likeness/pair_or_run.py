"""Question Q4 of the chapter "Meaning as Likeness" (section "Is a Distance a Property of the Pair or of the Run?"): how much of where a
pair sits in the cosines of a space belongs to the pair, and how much to the run that made the space?

The first three questions of the chapter read one run of each model (seed 0). This one asks whether what they read would be read again.
The cosine itself cannot be compared between runs (a loss sets its scale), so the unit is the position of a pair in its own space: the
percentile of its cosine among the pairs of two WordNet words that hold none of the eight relations of `relation_collapse.py` (exact, every
pair scored, the null of Q1.3), turned into a standard score of the normal law. By construction the pairs of neither have position 0 and
spread 1 in every space; a position of 2 is about the 98th percentile of the null, of 3 the 99.9th. No number of neighbours is chosen (k) and
no cosine is compared between spaces.

Runs: three seeds of SGNS and of PPMI-SVD on text8 (the seed of PPMI-SVD only changes the randomized SVD, so it is a floor and not a
seed in the sense of SGNS), the two halves of text8 for each model (each trained on half of the text, so a half differs from the whole
text in size as well as in content), and the two models. Pairs: the pairs of the eight relations of Q1.2 (each pair once, under the first
relation of the list in the pooled analyses; in the table of relations a pair counts in every relation it holds, as in Q1.2), and
1,000,000 random pairs of two WordNet words that hold none of them (the baseline). Intervals are 95% percentile bootstraps over the words.

Four tests. (1) Reliability: the intraclass correlation (ICC(1)) of the position of a pair over the three SGNS seeds, on the relation
pairs, on the pairs of neither and on both together; 1 is a position that is a property of the pair, 0 one that is a property of the run.
(2) The variance of the position of the pooled pairs over the three seeds, split into the seeds (within a pair), the relation (nine
groups), the frequency cell of the pair (the band of the rarer word by the band of the other, five bands each) and both together, with
the rest as what is particular to the pair. (3) For each relation and for the pairs of neither, the mean position, the spread of a pair
over the seeds, and the mean absolute difference of its position between two runs that differ by a seed, by half of the text, or by the
model. (4) Do relation pairs keep their place better across seeds than pairs of neither that are matched with them? The pairs are
matched on the position in PPMI-SVD (seed 0; a reference that does not share the noise of the SGNS seeds) in strata of half a unit and on
the frequency cell, and the difference is the mean spread over the three SGNS seeds of the pairs of neither minus that of the relation
pairs, averaged over the strata with the weight of the relation pairs.

Expectation (written before the run, from the rotation test of tmp/possible_paper and from the section on many runs): (a) every relation
sits above the null in every seed and in the same order, and the position of each relation is larger than its spread over seeds, so the
trace of Q1.2 is not an accident of one seed; (b) most of the variance of the position of a pair belongs to the pair and not to the seed
(ICC above 0.8 over the pooled pairs), and the relation explains a minority of it (under half), so which pairs are near is mostly not
what a dictionary names; (c) matched in this way, relation pairs vary across seeds less than pairs of neither (a positive difference),
as the one earlier report of the same kind says for the neighbours of two runs (Bravo Candel, in Pierrejean 2020, p. 110); (d) a change of
model moves a pair farther than a change of seed but by less than twice as much, since the gap between PPMI-SVD and SGNS was close to the
seed gap of SGNS in the rotation test.

Prints every number and a verdict for each part; saves results/pair_or_run.json and the figure pair_or_run.png (drawn by
pair_or_run_figures.py). Needs the spaces of train_spaces.py (sgns_s0 to s2, ppmi_svd_s0 to s2, and the halves A and B of both).
"""
from __future__ import annotations

import itertools

import numpy as np
from scipy.stats import norm, spearmanr

import gallery
import gallery_frequency as freq
import judges
import pair_or_run_figures as figures
import relation_collapse as rc
import utils

SGNS = [f"sgns_s{i}" for i in range(3)]
PPMI = [f"ppmi_svd_s{i}" for i in range(3)]
HALVES = ["sgns_A", "sgns_B", "ppmi_svd_A", "ppmi_svd_B"]
KINDS = {"seed (SGNS)": list(itertools.combinations(SGNS, 2)), "text half (SGNS)": [("sgns_A", "sgns_B")],
         "seed (PPMI-SVD)": list(itertools.combinations(PPMI, 2)), "text half (PPMI-SVD)": [("ppmi_svd_A", "ppmi_svd_B")],
         "model": [(p, s) for p in PPMI for s in SGNS]}
ANY, NEITHER = "any relation", "neither"
NEITHER_SAMPLE = 1_000_000
RESAMPLES = 100
STEP = 0.5  # width of a stratum of position in the matched comparison
CLIP = 1e-8  # the null has 1.6 x 10^8 pairs, so a position cannot honestly go past about 5.9
CELLS = freq.FREQ_BANDS * freq.FREQ_BANDS


def fmt(est, digits: int = 2) -> str:
    return f"{est[0]:.{digits}f} [{est[1]:.{digits}f}, {est[2]:.{digits}f}]"


# --- the position of a pair in its space
def position_of_bins(null: np.ndarray) -> np.ndarray:
    """For each bin of the cosine, the standard score of the percentile of the null that it reaches (the pairs of the bin count half)."""
    q = (np.cumsum(null) - null / 2) / null.sum()
    return norm.ppf(np.clip(q, CLIP, 1 - CLIP))


def positions(emb: np.ndarray, z_of_bin: np.ndarray, pairs: np.ndarray) -> np.ndarray:
    return z_of_bin[gallery.pair_bins(emb, pairs)]


# --- statistics of one set of pairs; x is (pairs, runs) and w the weight of each pair (the draws of a bootstrap sample)
def icc(x: np.ndarray, w: np.ndarray) -> float:
    """ICC(1) of the rows of `x` (pairs) over its columns (runs): (MSB - MSW) / (MSB + (k - 1) MSW). 1 if the runs agree on every pair
    (the position is a property of the pair), 0 if what separates pairs is no more than what separates runs."""
    k, total = x.shape[1], w.sum()
    m = x.mean(axis=1)
    grand = (w * m).sum() / total
    between = k * (w * (m - grand) ** 2).sum() / (total - 1)
    within = (w * ((x - m[:, None]) ** 2).sum(axis=1)).sum() / (total * (k - 1))
    return float((between - within) / (between + (k - 1) * within))


def variance_shares(x: np.ndarray, w: np.ndarray, label: np.ndarray, cell: np.ndarray, groups: int) -> np.ndarray:
    """Shares of the variance of the positions (pairs x runs) that belong to: the runs within a pair (corrected so that its complement
    is the ICC), the label, the frequency cell, both together, and what is particular to the pair (the rest)."""
    k, total = x.shape[1], w.sum()
    m = x.mean(axis=1)
    grand = (w * m).sum() / total
    sst = (w * ((x - grand) ** 2).sum(axis=1)).sum()
    ssw = (w * ((x - m[:, None]) ** 2).sum(axis=1)).sum()

    def explained(group: np.ndarray, size: int) -> float:
        mass = np.bincount(group, weights=w, minlength=size)
        mean = np.bincount(group, weights=w * m, minlength=size) / np.maximum(mass, 1e-12)
        return k * float((mass * (mean - grand) ** 2).sum())

    seed = ssw * k / (k - 1) / sst  # the deviations from the mean of k runs are too small by (k - 1) / k
    both = explained(label * CELLS + cell, groups * CELLS) / sst
    return np.array([seed, explained(label, groups) / sst, explained(cell, CELLS) / sst, both, 1 - seed - both])


def class_statistics(runs: dict[str, np.ndarray], w: np.ndarray) -> np.ndarray:
    """Mean position over the three SGNS seeds, the mean spread of a pair over them (standard deviation, n - 1), and the mean absolute
    difference of a pair between two runs for each kind of change in KINDS."""
    x = np.column_stack([runs[s] for s in SGNS])
    out = [np.average(x.mean(axis=1), weights=w), np.average(x.std(axis=1, ddof=1), weights=w)]
    for pairs in KINDS.values():
        out.append(np.mean([np.average(np.abs(runs[a] - runs[b]), weights=w) for a, b in pairs]))
    return np.array(out)


def matched_difference(spread: np.ndarray, stratum: np.ndarray, w: np.ndarray, is_relation: np.ndarray) -> float:
    """Mean spread of the pairs of neither minus that of the relation pairs inside each stratum, averaged with the weight of the
    relation pairs of the stratum; a stratum without pairs of neither is left out."""
    size = stratum.max() + 1
    mass = {r: np.bincount(stratum[is_relation == r], weights=w[is_relation == r], minlength=size) for r in (0, 1)}
    mean = {r: np.bincount(stratum[is_relation == r], weights=w[is_relation == r] * spread[is_relation == r], minlength=size)
            / np.maximum(mass[r], 1e-12) for r in (0, 1)}
    use = (mass[0] > 0) & (mass[1] > 0)
    return float(((mean[0] - mean[1])[use] * mass[1][use]).sum() / mass[1][use].sum())


def bootstrap(pairs: np.ndarray, statistic, resamples: int = RESAMPLES, seed: int = 0):
    """A vector statistic of `weights` (one per pair) and its 95% percentile interval from resampling the words: a pair counts as
    often as the product of the times its two words were drawn (the pairs of a set share their words)."""
    words, inverse = np.unique(pairs, return_inverse=True)
    inverse = inverse.reshape(pairs.shape)
    rng = np.random.default_rng(seed)
    point = np.asarray(statistic(np.ones(len(pairs))), dtype=float)
    draws = []
    for _ in range(resamples):
        times = np.bincount(rng.integers(0, len(words), len(words)), minlength=len(words))
        draws.append(statistic((times[inverse[:, 0]] * times[inverse[:, 1]]).astype(float)))
    low, high = np.nanpercentile(np.array(draws), [2.5, 97.5], axis=0)
    return point, low, high


def triples(point, low, high) -> list[list[float]]:
    return [[float(a), float(b), float(c)] for a, b, c in zip(np.atleast_1d(point), np.atleast_1d(low), np.atleast_1d(high))]


# --- the pairs
def draw_neither(covered: np.ndarray, held: np.ndarray, size: int, n: int, seed: int = 0) -> np.ndarray:
    """`n` seeded pairs (i < j) of two WordNet words that hold none of the eight relations, drawn uniformly, each once, in random order."""
    rng = np.random.default_rng(seed)
    words = np.flatnonzero(covered)
    a, b = rng.choice(words, 2 * n), rng.choice(words, 2 * n)
    pairs = np.column_stack([np.minimum(a, b), np.maximum(a, b)])[a != b]
    keys = utils.pair_keys(pairs, size)
    _, first = np.unique(keys, return_index=True)
    pairs = pairs[np.sort(first)]
    pairs = pairs[~np.isin(utils.pair_keys(pairs, size), utils.pair_keys(held, size))]
    return pairs[:n].astype(np.int32)


def load_spaces(covered: np.ndarray, pairs: dict) -> tuple[dict, dict]:
    """Each space and, for each, the position of every bin of the cosine (the null histogram is kept in the cache: it takes minutes)."""
    embeddings, z = {}, {}
    for name in SGNS + PPMI + HALVES:
        embeddings[name] = utils.load_space(name)
        path = utils.cached(f"null_{name}", "npy")
        if not path.exists():
            np.save(path, rc.neither_histogram(embeddings[name], covered, pairs))
        z[name] = position_of_bins(np.load(path))
    return embeddings, z


def main() -> None:
    vocab, index, _ = utils.load_vocab()
    size = len(vocab)
    pairs, _, covered = judges.judged_pairs(vocab, index)
    rel = {n: pairs[n][covered[pairs[n]].all(axis=1)] for n in judges.RELATIONS}
    first = utils.first_label(rel, judges.RELATIONS, size)  # each pair under the first relation that it holds
    held = np.concatenate([first[n] for n in judges.RELATIONS]).astype(np.int32)
    label_held = np.concatenate([np.full(len(first[n]), i) for i, n in enumerate(judges.RELATIONS)])
    neither = draw_neither(covered, held, size, NEITHER_SAMPLE)
    band = freq.word_band(size)
    print(f"pairs of two WordNet words: {len(held):,} hold at least one of the eight relations (each once), "
          f"{sum(len(v) for v in rel.values()):,} counting a pair in every relation it holds; {len(neither):,} pairs of neither drawn")

    embeddings, z = load_spaces(covered, pairs)
    sets = {**rel, ANY: held, NEITHER: neither}
    P = {name: {s: positions(embeddings[s], z[s], p) for s in z} for name, p in sets.items()}
    results: dict = {"pairs": {name: len(p) for name, p in sets.items()}, "runs": {"sgns": SGNS, "ppmi_svd": PPMI, "halves": HALVES}}

    print("\nsanity: the pairs of neither have position 0 and spread 1 in every space (mean, standard deviation)")
    for s in z:
        v = P[NEITHER][s]
        print(f"  {s:12s} {v.mean():+.3f} {v.std():.3f}")

    # test 3: the table of relations (a pair counts in every relation that it holds)
    names = judges.RELATIONS + [ANY, NEITHER]
    print("\ntest 3: position of the pairs of each relation, and what changes it (mean over the three SGNS seeds; the spread of a pair over the seeds;\n"
          "  mean absolute difference of a pair between two runs)")
    header = ["mean position", "spread over seeds", *KINDS]
    results["classes"] = {}
    for name in names:
        x = {s: P[name][s] for s in P[name]}
        point, low, high = bootstrap(sets[name], lambda w, x=x: class_statistics(x, w))
        results["classes"][name] = dict(zip(header, triples(point, low, high)), n=len(sets[name]))
        print(f"  {name:13s} n={len(sets[name]):>9,}  " + "  ".join(f"{h}: {fmt(t)}" for h, t in zip(header, triples(point, low, high))))
    model_over_seed = {n: results["classes"][n]["model"][0] / results["classes"][n]["seed (SGNS)"][0] for n in names}
    results["model_over_seed"] = model_over_seed
    print("  gap of the model over gap of the seed (SGNS): " + ", ".join(f"{n} {v:.2f}" for n, v in model_over_seed.items()))

    seed_means = {n: [float(P[n][s].mean()) for s in SGNS] for n in judges.RELATIONS + [ANY]}
    results["relation_means_by_seed"] = seed_means
    orders = [spearmanr([seed_means[n][i] for n in judges.RELATIONS], [seed_means[n][j] for n in judges.RELATIONS]).statistic
              for i, j in itertools.combinations(range(3), 2)]
    results["order_spearman_between_seeds"] = [float(o) for o in orders]
    print(f"  order of the eight relations by mean position, Spearman between seeds: {', '.join(f'{o:.2f}' for o in orders)}")
    results["trace_over_spread"] = {n: results["classes"][n]["mean position"][0] / results["classes"][n]["spread over seeds"][0] for n in judges.RELATIONS}
    print("  mean position over spread over seeds: " + ", ".join(f"{n} {v:.1f}" for n, v in results["trace_over_spread"].items()))

    # tests 1 and 2: the pooled pairs (the relation pairs and as many pairs of neither)
    n_held = len(held)
    pool = np.concatenate([held, neither[:n_held]])
    label = np.concatenate([label_held, np.full(n_held, len(judges.RELATIONS))])
    cell = freq.cell_of(pool, band)
    x_sgns = np.column_stack([np.concatenate([P[ANY][s], P[NEITHER][s][:n_held]]) for s in SGNS])
    parts = {"pooled pairs": slice(None), "relation pairs": slice(0, n_held), "pairs of neither": slice(n_held, None)}
    print("\ntest 1: ICC over the three SGNS seeds (1: the position is a property of the pair; 0: of the run)")
    results["icc"] = {}
    for name, part in parts.items():
        est = triples(*bootstrap(pool[part], lambda w, p=part: [icc(x_sgns[p], w)]))[0]
        results["icc"][name] = est
        print(f"  {name:17s} {fmt(est)}")
    x_ppmi = np.column_stack([np.concatenate([P[ANY][s], P[NEITHER][s][:n_held]]) for s in PPMI])
    results["icc_ppmi"] = triples(*bootstrap(pool, lambda w: [icc(x_ppmi, w)]))[0]
    print(f"  (PPMI-SVD seeds, pooled pairs, a floor: {fmt(results['icc_ppmi'])})")

    print("\ntest 2: variance of the position of the pooled pairs over the three SGNS seeds, by what it belongs to")
    labels = ["the seed (within a pair)", "the relation (9 groups)", "the frequency cell (25)", "relation and frequency cell", "particular to the pair"]
    shares = triples(*bootstrap(pool, lambda w: variance_shares(x_sgns, w, label, cell, len(judges.RELATIONS) + 1)))
    results["variance_shares"] = dict(zip(labels, shares))
    for lab, est in zip(labels, shares):
        print(f"  {lab:30s} {100 * est[0]:5.1f}% [{100 * est[1]:.1f}%, {100 * est[2]:.1f}%]")
    print("  (the seed, the relation with the cell, and what is particular to the pair add to 100%; the relation and the cell alone are parts of the third)")

    print("\nagreement of the order of the pooled pairs between runs (Spearman)")
    results["spearman"] = {}
    for kind, run_pairs in KINDS.items():
        rho = float(np.mean([spearmanr(np.concatenate([P[ANY][a], P[NEITHER][a][:n_held]]),
                                       np.concatenate([P[ANY][b], P[NEITHER][b][:n_held]])).statistic for a, b in run_pairs]))
        results["spearman"][kind] = rho
        print(f"  {kind:22s} {rho:.3f}")

    # test 4: matched on the position in PPMI-SVD and the frequency cell
    print("\ntest 4: spread over the three SGNS seeds of the pairs of neither minus that of the relation pairs, matched on the position in PPMI-SVD\n"
          "  (strata of half a unit) and on the frequency cell; positive: relation pairs keep their place better")
    results["matched"] = {}
    for name in judges.RELATIONS + [ANY]:
        n = len(sets[name])
        both = np.concatenate([sets[name], neither])
        stratum = np.concatenate([np.clip(np.floor(P[name]["ppmi_svd_s0"] / STEP).astype(int), -12, 12) + 12,
                                  np.clip(np.floor(P[NEITHER]["ppmi_svd_s0"] / STEP).astype(int), -12, 12) + 12]) * CELLS + freq.cell_of(both, band)
        spread = np.column_stack([np.concatenate([P[name][s], P[NEITHER][s]]) for s in SGNS]).std(axis=1, ddof=1)
        is_relation = np.concatenate([np.ones(n), np.zeros(len(neither))]).astype(int)
        est = triples(*bootstrap(both, lambda w: [matched_difference(spread, stratum, w, is_relation)]))[0]
        raw = (float(spread[is_relation == 0].mean()) - float(spread[is_relation == 1].mean()))
        results["matched"][name] = {"difference": est, "unmatched": raw, "n": n}
        print(f"  {name:13s} matched {fmt(est, 3)}   without matching {raw:+.3f}")

    verdicts(results)
    utils.save_results("pair_or_run", results)
    figures.figure(results)


def verdicts(r: dict) -> None:
    print("\nverdicts on the expectation")
    order_ok = min(r["order_spearman_between_seeds"]) > 0.9
    above = all(r["classes"][n]["mean position"][1] > 0 for n in judges.RELATIONS)
    over = min(r["trace_over_spread"].values())
    print(f"  (a) every relation above the null in the mean over seeds: {above}; order kept between seeds (Spearman > 0.9): {order_ok}; "
          f"smallest mean position over spread: {over:.1f}")
    icc_pool, relation_share = r["icc"]["pooled pairs"][0], r["variance_shares"]["the relation (9 groups)"][0]
    print(f"  (b) ICC of the pooled pairs {icc_pool:.2f} (expected above 0.8: {icc_pool > 0.8}); the relation explains {100 * relation_share:.0f}% "
          f"of the variance (expected under half: {relation_share < 0.5})")
    m = r["matched"][ANY]["difference"]
    print(f"  (c) matched difference for any relation {m[0]:+.3f} [{m[1]:+.3f}, {m[2]:+.3f}] (expected above 0: {m[1] > 0})")
    ratio = r["model_over_seed"][ANY]
    print(f"  (d) gap of the model over gap of the seed, relation pairs: {ratio:.2f} (expected between 1 and 2: {1 < ratio < 2})")


if __name__ == "__main__":
    main()
