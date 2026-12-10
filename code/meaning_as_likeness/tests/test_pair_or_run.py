"""Unit tests of the helpers of pair_or_run.py, with known answers."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pair_or_run as por  # noqa: E402


def test_position_of_the_null_is_standard_normal():
    """Pairs of the null spread evenly over the percentiles have position 0 on average and spread 1."""
    null = np.ones(2000)  # every bin holds the same number of pairs
    z = por.position_of_bins(null)
    assert abs(z.mean()) < 1e-9 and abs(z.std() - 1) < 0.01
    assert np.all(np.diff(z) > 0)  # a nearer bin has a larger position


def test_icc_is_one_when_runs_agree_and_zero_without_a_pair_effect():
    rng = np.random.default_rng(0)
    pair = rng.normal(size=5000)
    same = np.column_stack([pair, pair, pair])
    assert abs(por.icc(same, np.ones(5000)) - 1) < 1e-9
    noise = rng.normal(size=(5000, 3))  # no pair effect: the runs are independent
    assert abs(por.icc(noise, np.ones(5000))) < 0.03
    half = pair[:, None] + rng.normal(size=(5000, 3))  # equal pair and run variance: ICC 0.5
    assert abs(por.icc(half, np.ones(5000)) - 0.5) < 0.03


def test_variance_shares_add_up_and_find_the_label():
    rng = np.random.default_rng(1)
    n = 6000
    label = rng.integers(0, 3, n)
    cell = rng.integers(0, por.CELLS, n)
    x = (label * 2.0)[:, None] + rng.normal(size=(n, 3)) * 0.5  # the label explains almost all of the pair part
    s = por.variance_shares(x, np.ones(n), label, cell, 3)
    assert abs(s[0] + s[3] + s[4] - 1) < 1e-9  # runs within a pair, the saturated model and the rest add to the total
    assert s[1] > 0.8 and s[2] < 0.05 and s[3] >= s[1] - 1e-9


def test_matched_difference_removes_a_difference_that_the_stratum_explains():
    """Relation pairs sit in a stable stratum (spread 1) and pairs of neither in a noisy one (spread 3): unmatched they differ by 2,
    matched on the stratum they do not differ. Within a shared stratum a real difference of 0.5 is found."""
    stratum = np.array([0] * 50 + [1] * 50 + [0] * 50 + [1] * 50)
    is_relation = np.array([1] * 100 + [0] * 100)
    spread = np.where(stratum == 0, 1.0, 3.0)
    assert abs(por.matched_difference(spread, stratum, np.ones(200), is_relation)) < 1e-12
    spread2 = spread + np.where(is_relation == 0, 0.5, 0.0)
    assert abs(por.matched_difference(spread2, stratum, np.ones(200), is_relation) - 0.5) < 1e-12


def test_class_statistics_gap_of_identical_runs_is_zero():
    runs = {name: np.linspace(-1, 3, 100) for names in por.KINDS.values() for pair in names for name in pair}
    out = por.class_statistics(runs, np.ones(100))
    assert abs(out[0] - 1.0) < 1e-12 and abs(out[1]) < 1e-12 and np.allclose(out[2:], 0)
