"""Unit tests of the helpers of gallery_frequency.py, with known answers."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gallery  # noqa: E402
import gallery_frequency as gf  # noqa: E402


def test_auc_of_histograms_known_values():
    a, b = np.zeros(gallery.BINS), np.zeros(gallery.BINS)
    a[10], b[5] = 3, 4
    assert gf.auc_of_histograms(a, b) == 1.0  # every positive is above every negative
    assert gf.auc_of_histograms(b, a) == 0.0
    b[10] = 4  # the negatives are half in the same bin: ties count one half
    assert abs(gf.auc_of_histograms(a, b) - 0.75) < 1e-12
    assert np.isnan(gf.auc_of_histograms(a, np.zeros(gallery.BINS)))


def test_matched_auc_removes_a_frequency_effect():
    """If the cosine depends only on the cell and not on the class, the matched AUC is 0.5 while the pooled AUC is not."""
    cells = gf.FREQ_BANDS * gf.FREQ_BANDS
    low, high = 400, 1600  # two cosine bins
    negative = np.zeros((cells, gallery.BINS))
    positive_cells = np.array([0] * 90 + [1] * 10)  # positives mostly in cell 0 ...
    positive_bins = np.array([high] * 90 + [low] * 10)  # ... where the cosine is high
    negative[0, high], negative[1, low] = 10, 90  # negatives mostly in cell 1, where it is low
    pooled = gf.auc_of_histograms(np.bincount(positive_bins, minlength=gallery.BINS).astype(float), negative.sum(axis=0))
    matched = gf.matched_auc(positive_cells, positive_bins, np.ones(100), negative)
    assert pooled > 0.8 and abs(matched - 0.5) < 1e-12


def test_cell_of_uses_the_rarer_word_first():
    band = np.array([0, 0, 1, 2, 4])
    assert gf.cell_of(np.array([[0, 4]]), band)[0] == 4 * gf.FREQ_BANDS + 0
    assert gf.cell_of(np.array([[2, 3]]), band)[0] == 2 * gf.FREQ_BANDS + 1


def test_average_counts_every_pair_of_the_vocabulary():
    """Four words, one word per bin. Rarer word w has w partners before it (0, 1, 2, 3 pairs); the pair (0, 1) is the only relation."""
    pairs = np.array([[0, 1]])
    bin_of = np.arange(4)
    rarer = gf.average_relations(pairs, np.ones(4), bin_of, rarer=True)
    assert np.isnan(rarer[0]) and abs(rarer[1] - 1.0) < 1e-12 and rarer[2] == 0 and rarer[3] == 0
    frequent = gf.average_relations(pairs, np.ones(4), bin_of, rarer=False)  # more frequent word w has 3 - w partners after it
    assert abs(frequent[0] - 1 / 3) < 1e-12 and frequent[1] == 0 and frequent[2] == 0 and np.isnan(frequent[3])


def test_rank_edges_give_bins_of_equal_size():
    edges = gf.rank_edges(30000)
    assert edges[0] == 0 and edges[-1] == 30000 and (np.diff(edges) == 3000).all()
    assert gf.bin_of_words(edges, 30000).max() == len(edges) - 2


def test_a_pair_that_repeats_counts_twice():
    pairs = np.array([[0, 1], [0, 1]])  # the pair holds two relations
    assert abs(gf.average_relations(pairs, np.ones(4), np.arange(4), rarer=True)[1] - 2.0) < 1e-12


def test_related_cosine_matches_the_direct_average(monkeypatch):
    monkeypatch.setattr(gf, "RESAMPLES", 5)
    rng = np.random.default_rng(0)
    emb = rng.standard_normal((40, 6))
    u = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    covered = np.ones(40)
    covered[[3, 17]] = 0
    related = np.array([[1, 5], [2, 9], [3, 8], [10, 30], [4, 39]])
    bin_of = np.arange(40) * 4 // 40
    out = gf.related_cosine_by_frequency(emb, {"union": related, "sub": related[:2]}, bin_of, covered)
    keys = {tuple(p) for p in related}
    for k in range(4):
        rel, unrel = [], []
        for i in range(40):
            for j in range(i + 1, 40):
                if bin_of[j] == k and covered[i] and covered[j]:
                    (rel if (i, j) in keys else unrel).append(u[i] @ u[j])
        assert np.isclose(out["unrelated"][k][0], np.mean(unrel))
        if rel:
            assert np.isclose(out["union"][k][0], np.mean(rel))


def test_stacked_draws_add_up_to_the_draw_of_the_union(monkeypatch):
    """With the same word draws, the average of two sets of pairs added is the average of the two sets taken together."""
    a, b = np.array([[0, 5], [1, 7]]), np.array([[2, 9], [3, 8], [4, 9]])
    sets = {"a": a, "b": b, "both": np.concatenate([a, b])}
    monkeypatch.setattr(gf, "RESAMPLES", 20)
    boots = gf.bootstrap_averages(sets, np.arange(10), True, 10)
    assert np.allclose(boots[:, 0] + boots[:, 1], boots[:, 2], equal_nan=True)
