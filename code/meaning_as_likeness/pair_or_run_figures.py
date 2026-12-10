"""The figure of the section "Is a Distance a Property of the Pair or of the Run?" (see pair_or_run.py, which computes what it shows),
drawn at the width of the text block of the book (6.5 inches). Nothing is computed here."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import relation_collapse_figures as base

RELATIONS_AND_BASELINE = ["any relation", "neither"]


def figure(result: dict) -> None:
    """Left: the position of the pairs of each relation (mean over pairs, one point per SGNS seed, so that the spread of the points is the
    run) against the null at 0. Middle: how far a pair moves between two runs that differ by a seed, by half of the text or by the model
    (mean absolute difference of position, relation pairs and pairs of neither). Right: the spread over the three SGNS seeds of the pairs of
    neither minus that of the relation pairs matched with them, the dashed line at 0 being no difference."""
    classes = result["classes"]
    names = base.by_group([n for n in classes if n not in RELATIONS_AND_BASELINE])
    rows = names + ["any relation"]
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 3.2), gridspec_kw={"width_ratios": [1.2, 1, 1], "wspace": 0.55})

    ax, y = axes[0], np.arange(len(rows))[::-1]
    for i, n in enumerate(rows):
        seeds = result["relation_means_by_seed"][n]
        ax.plot(seeds, [y[i]] * len(seeds), "o", ms=5, mfc="none", color="tab:blue")
    ax.axvline(0, color="black", lw=0.6, ls="--")
    ax.set_yticks(y, rows, fontsize=6)
    base.color_ticks(ax.get_yticklabels())
    ax.set_xlabel("mean position of the pairs\n(one circle per SGNS seed)", fontsize=7)
    ax.tick_params(labelsize=6)

    ax = axes[1]
    kinds = ["seed (SGNS)", "text half (SGNS)", "model"]
    x = np.arange(len(kinds))
    for k, (name, color) in enumerate((("any relation", "tab:brown"), ("neither", "grey"))):
        est = [classes[name][kind] for kind in kinds]
        ax.errorbar(x + (k - 0.5) * 0.25, [e[0] for e in est], yerr=base.errors(est), fmt="o", ms=3, capsize=2, color=color,
                    label="relation pairs" if name == "any relation" else "pairs of neither")
    ax.set_xticks(x, ["seed", "half of\nthe text", "model"], fontsize=6)
    ax.set_ylabel("distance moved between runs\n(position units)", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.legend(fontsize=6)

    ax = axes[2]
    est = [result["matched"][n]["difference"] for n in rows]
    ax.errorbar([e[0] for e in est], y, xerr=base.errors(est), fmt="o", ms=3, capsize=2, color="tab:blue")
    ax.axvline(0, color="black", lw=0.6, ls="--")
    ax.set_yticks(y, [])
    ax.set_ylim(axes[0].get_ylim())
    ax.set_xlabel("spread over seeds, neither\nminus relation, matched", fontsize=7)
    ax.tick_params(labelsize=6)
    base.save(fig, "pair_or_run")
