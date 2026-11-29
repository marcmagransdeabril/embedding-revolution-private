"""Question Q1 of the chapter "Meaning as Likeness" (section "A Gallery of Neighbours"), sixth test: does the frequency of the words
explain what the judge and the cosine show?

Two questions about the pairs of words that WordNet 3.0 covers, with the frequency of a word given by its band of rank (the
vocabulary is sorted by frequency; five equal bands, 0 the most frequent):

1. How many relations does a pair hold, on average, as a function of the frequency of its words? The average number of the eight
   relations of the next section per pair of the vocabulary (a pair that holds two counts twice), split by relation so that the parts
   add up to the total, and the share of pairs that hold at least one; as a function of the frequency of the rarer word of the pair
   and of the more frequent one, in bins of equal width in log rank (the 100 most frequent words in the first). The denominator is every pair of the vocabulary. This
   describes the judges and not the spaces; the intervals resample the words.
2. Does the AUC of the gallery survive when pairs are compared only with pairs of the same frequency? A pair belongs to a cell (band
   of the rarer word, band of the other word). The matched AUC is the AUC inside each cell, averaged with the weight of the
   relation pairs of the cell, so that the pairs of neither are reweighted to the frequency profile of the relation pairs.
   The interval resamples the words, as in `gallery.py`, with the cell weights recomputed at each resample.

Expectation (written before the run): the relation pairs are concentrated among frequent words, so the matched AUC is a little
below the unmatched one but stays well above 0.5, and the order of the gallery (antonyms nearer than synonyms) is kept.
Prints every number and a verdict; saves results/gallery_frequency.json and the figure gallery_frequency.png (drawn by gallery_figures.py). Uses the exact histograms of `gallery.py` (every pair).
"""
from __future__ import annotations

import numpy as np

import gallery
import gallery_figures as figures
import relation_collapse as relations
import utils

FREQ_BANDS = 5  # bands of rank, so that the 16,086 synonym pairs fill the 15 cells (rarer band <= other band)
RESAMPLES = 200
RATE_BINS = 10
ANY = relations.ANY  # pairs that hold at least one relation (a pair counts once)
TOTAL = "all relations"  # a pair counts once for each relation that it holds: the stacked parts add up to it


def word_band(size: int) -> np.ndarray:
    """Frequency band of each word: equal slices of the rank (the vocabulary is sorted by frequency)."""
    return np.arange(size) * FREQ_BANDS // size


def cell_of(pairs: np.ndarray, band: np.ndarray) -> np.ndarray:
    """Cell of a pair of word indices (i < j): band of the rarer word times FREQ_BANDS plus band of the other. The rarer word has the
    larger index, so the cell is (band of j, band of i)."""
    return band[pairs[:, 1]] * FREQ_BANDS + band[pairs[:, 0]]


def histograms_by_cell(emb: np.ndarray, covered: np.ndarray, band: np.ndarray, block: int = 1000) -> np.ndarray:
    """Histogram of the cosine (the bins of gallery.py) of every pair of covered words, for each cell: array (cells, bins)."""
    u = utils.unit(emb.astype(np.float32))
    n = len(u)
    out = np.zeros(FREQ_BANDS * FREQ_BANDS * gallery.BINS, dtype=np.int64)
    for start in range(0, n, block):
        rows = np.arange(start, min(start + block, n))
        cols = np.arange(start, n)
        keep = (rows[:, None] < cols[None, :]) & covered[rows][:, None] & covered[cols][None, :]
        bins = gallery.to_bin(u[rows] @ u[cols].T)
        cells = band[cols][None, :] * FREQ_BANDS + band[rows][:, None]
        out += np.bincount((cells * gallery.BINS + bins)[keep], minlength=len(out))
    return out.reshape(FREQ_BANDS * FREQ_BANDS, gallery.BINS)


def auc_of_histograms(positive: np.ndarray, negative: np.ndarray) -> float:
    """P(a positive pair is nearer than a negative one), ties counting one half, from two histograms over the same bins (or
    their weights). NaN if one of them is empty."""
    p, q = positive.sum(), negative.sum()
    if p == 0 or q == 0:
        return float("nan")
    below = np.cumsum(negative) - negative
    return float((positive * (below + negative / 2)).sum() / (p * q))


def matched_auc(positive_cells: np.ndarray, positive_bins: np.ndarray, weights: np.ndarray, negative: np.ndarray) -> float:
    """AUC inside each cell, averaged with the (weighted) number of positive pairs of the cell. `negative` is (cells, bins). Cells
    without positives or without negatives are left out."""
    cells = negative.shape[0]
    positive = np.bincount(positive_cells * gallery.BINS + positive_bins, weights=weights, minlength=cells * gallery.BINS)
    positive = positive.reshape(cells, gallery.BINS)
    areas = np.array([auc_of_histograms(positive[c], negative[c]) for c in range(cells)])
    mass = positive.sum(axis=1)
    use = ~np.isnan(areas) & (mass > 0)
    return float((areas[use] * mass[use]).sum() / mass[use].sum())


def bootstrap_matched_auc(pairs: np.ndarray, bins: np.ndarray, band: np.ndarray, negative: np.ndarray, size: int,
                          seed: int = 0) -> tuple[float, float, float]:
    """The matched AUC with a 95% percentile interval over the words (each word drawn with replacement, a pair counting as often as the
    product of the draws of its two words); the negatives are not resampled."""
    cells = cell_of(pairs, band)
    point = matched_auc(cells, bins, np.ones(len(pairs)), negative)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(RESAMPLES):
        times = np.bincount(rng.integers(0, size, size), minlength=size)
        w = (times[pairs[:, 0]] * times[pairs[:, 1]]).astype(float)
        if w.sum() > 0:
            boots.append(matched_auc(cells, bins, w, negative))
    low, high = np.percentile(boots, [2.5, 97.5])
    return point, float(low), float(high)


def rank_edges(size: int) -> np.ndarray:
    """Edges of the rank bins: the 100 most frequent words (a few hundred pairs each of function words) form the first bin, and the
    others are equal in log rank, so that no bin holds a handful of words. Bin k holds the ranks edges[k] to edges[k + 1] - 1."""
    return np.unique(np.concatenate([[0], np.round(np.logspace(2, np.log10(size), RATE_BINS)).astype(int)]))


def bin_of_words(edges: np.ndarray, size: int) -> np.ndarray:
    return np.searchsorted(edges, np.arange(size), side="right") - 1


def average_relations(pairs: np.ndarray, times: np.ndarray, bin_of: np.ndarray, rarer: bool) -> np.ndarray:
    """For each bin of the rarer (or of the more frequent) word of a pair, the average number of times that a pair of the vocabulary
    is in `pairs` (a share if the pairs are distinct, a count per pair if a pair can repeat). A word counts `times` times (1 each, or the draws of a bootstrap sample). The pairs of the vocabulary whose rarer
    word is w are all the pairs of w with the words before it, and those whose more frequent word is w, the pairs with the words after it."""
    nbins = bin_of.max() + 1
    a, b = pairs[:, 0], pairs[:, 1]  # a < b: b is the rarer word
    held = np.bincount(bin_of[b if rarer else a], weights=times[a] * times[b], minlength=nbins)
    before = np.cumsum(times) - times
    partners = before if rarer else times.sum() - np.cumsum(times)
    every = np.bincount(bin_of, weights=times * partners, minlength=nbins)
    return np.where(every > 0, held / np.where(every > 0, every, 1), np.nan)


def average_intervals(pairs: np.ndarray, bin_of: np.ndarray, rarer: bool, size: int, seed: int = 0) -> np.ndarray:
    """(bins, 3): the average in each bin with its 95% percentile interval over the words (the same draws for every set of pairs)."""
    point = average_relations(pairs, np.ones(size), bin_of, rarer)
    rng = np.random.default_rng(seed)
    boots = np.array([average_relations(pairs, np.bincount(rng.integers(0, size, size), minlength=size).astype(float), bin_of, rarer)
                      for _ in range(RESAMPLES)])
    low, high = np.nanpercentile(boots, [2.5, 97.5], axis=0)
    return np.column_stack([point, low, high])


def relation_rates(pairs: dict, counts: np.ndarray, size: int) -> dict:
    """The average number of relations of a pair (all together, any, and each of the eight), by frequency of the rarer and of the more
    frequent word of the pair."""
    sets = {name: pairs[name] for name in relations.RELATIONS}
    keys = np.unique(np.concatenate([utils.pair_keys(p, size) for p in sets.values()]))
    sets = {TOTAL: np.concatenate(list(sets.values())), ANY: np.column_stack([keys // size, keys % size]), **sets}
    edges = rank_edges(size)
    bin_of = bin_of_words(edges, size)
    x = [float(np.exp(np.log(counts[edges[k]:edges[k + 1]]).mean())) for k in range(len(edges) - 1)]  # geometric mean count of a bin
    out = {"edges": edges.tolist(), "count_of_bin": x, "rarer": {}, "more_frequent": {}}
    for label, rarer in (("rarer", True), ("more_frequent", False)):
        for name, p in sets.items():
            out[label][name] = average_intervals(p, bin_of, rarer, size).tolist()
    return out


def print_rates(rates: dict) -> None:
    for label in ("rarer", "more_frequent"):
        print(f"\naverage number of relations per 1,000 pairs of the vocabulary, by the {label.replace('_', ' ')} word of the pair:")
        for k, x in enumerate(rates["count_of_bin"]):
            total, any_ = (np.array(rates[label][n][k]) * 1000 for n in (TOTAL, ANY))
            print(f"  count {x:>9,.0f}: all relations {gallery.fmt(tuple(total))}   at least one {gallery.fmt(tuple(any_))}")


def analyse(name: str, emb: np.ndarray, syn, ant, band, covered) -> dict:
    by_cell = histograms_by_cell(emb, covered, band)
    sb, ab = gallery.pair_bins(emb, syn), gallery.pair_bins(emb, ant)
    sc, ac = cell_of(syn, band), cell_of(ant, band)
    count = lambda cells, bins: np.bincount(cells * gallery.BINS + bins, minlength=by_cell.size).reshape(by_cell.shape)
    syn_h, ant_h = count(sc, sb), count(ac, ab)
    neither = by_cell - syn_h - ant_h
    size = len(emb)
    out = {"synonym_vs_neither": bootstrap_matched_auc(syn, sb, band, neither, size),
           "antonym_vs_neither": bootstrap_matched_auc(ant, ab, band, neither, size),
           "synonym_vs_antonym": bootstrap_matched_auc(syn, sb, band, ant_h, size)}
    print(f"\n{name}: matched AUC (95% interval over words), pairs compared only with pairs of the same cell")
    for key, value in out.items():
        print(f"  {key:20s} {gallery.fmt(value)}")
    return out


def main() -> None:
    vocab, index, counts = utils.load_vocab()
    size = len(vocab)
    band = word_band(size)
    syn, ant, covered = utils.wordnet_pairs(index)
    print(f"{covered.sum():,} covered words, {len(syn):,} synonym pairs, {len(ant):,} antonym pairs")
    pairs, _, _ = relations.judged_pairs(vocab, index)
    results = {"bands": FREQ_BANDS, "rates": relation_rates(pairs, counts, size), "matched_auc": {}}
    print_rates(results["rates"])
    top = np.array(results["rates"]["rarer"][TOTAL])
    assert np.nanmax(top[:, 0]) > 2 * top[-1, 0], "relations are expected to be commoner among frequent words than among the rarest"
    for name, stem in gallery.SPACES.items():
        results["matched_auc"][name] = analyse(name, utils.load_space(stem), syn, ant, band, covered)
    for name, table in results["matched_auc"].items():
        assert table["synonym_vs_neither"][1] > 0.5 and table["antonym_vs_neither"][1] > 0.5, f"{name}: a relation lost its trace"
        order = "kept" if table["synonym_vs_antonym"][2] < 0.5 else "not kept"
        print(f"verdict {name}: both relations stay above 0.5 when matched on frequency; antonyms nearer than synonyms is {order}")
    utils.save_results("gallery_frequency", results)
    figures.frequency_relations(results["rates"], relations.RELATIONS, TOTAL, ANY)


if __name__ == "__main__":
    main()
