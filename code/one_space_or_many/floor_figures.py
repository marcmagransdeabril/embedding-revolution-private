"""The figures of the section "How Much a Model Disagrees With Itself" (see floor.py, which computes what they show). Each one is drawn at
the width of the text block of the book (6.5 inches). Nothing is computed here."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

FIGURES = Path(__file__).resolve().parents[2] / "figures" / "one_space_or_many"
STYLE = {"seed": ("o-", "same piece, two seeds"), "piece": ("s--", "two pieces")}  # the marker is used only where points are drawn


def save(fig, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def words_label(words: int) -> str:
    return f"{words / 1e6:.1f}M" if words < 1e7 else f"{words / 1e6:.0f}M"


def colors_of(divisors: list[int]) -> dict:
    """One colour per size of text, from light (the smallest) to dark (the largest)."""
    shades = plt.cm.viridis(np.linspace(0.9, 0.05, len(divisors)))
    return dict(zip(divisors, shades))


def agreement(results: dict, families: dict, divisors: list[int]) -> None:
    """Agreement of two runs on the ranking of the vocabulary, by frequency band of the query word (each band is 3,000 words of the
    vocabulary, from the rarest, band 0, to the most frequent, band 9; the ranks under the bands are in thousands). One panel per
    family; colour is the size of the pieces of text (number of words in the legend), solid lines are two seeds on one piece and
    dashed lines two pieces. The shaded band is the range over the pairs of runs."""
    fig, axes = plt.subplots(1, len(families), figsize=(6.5, 3.2), sharey=True)
    x = np.arange(10)
    colors = colors_of(divisors)
    for ax, family in zip(axes, families):
        for d in divisors:
            for kind, (style, label) in STYLE.items():
                rows = results["agreement"][f"{family}|{d}"][kind]
                ax.plot(x, [r["mean"] for r in rows], style[1:] if kind == "piece" else "-", color=colors[d], lw=1.1,
                        label=f"{words_label(results['words'][str(d)])} words, {label}" if family == "PPMI-SVD" else None)
                ax.fill_between(x, [r["min"] for r in rows], [r["max"] for r in rows], color=colors[d], alpha=0.25, lw=0)
        ax.set_title(family, fontsize=8)
        ax.set_xticks(x, [f"{b}\n{(9 - b) * 3}-{(10 - b) * 3}k" for b in x], fontsize=6)
        ax.set_xlabel("frequency band of the query word\n(rank of the words in thousands)", fontsize=7)
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("agreement of two runs\n(correlation of the log-ranks)")
    axes[0].legend(fontsize=4.5, loc="lower right", ncol=1)
    save(fig, "floor_agreement")


def by_size(results: dict, families: dict, divisors: list[int]) -> None:
    """Agreement of two runs against the number of words of the text of each run, for words of the rarest band (0), a middle band (5)
    and the most frequent band (9), in each family. Solid lines: two seeds on one piece; dashed: two pieces. Bars: the range over the
    pairs of runs of the mean of the band."""
    fig, axes = plt.subplots(1, len(families), figsize=(6.5, 3.0), sharey=True)
    x = np.array([results["words"][str(d)] for d in divisors])
    tones = {0: "tab:red", 5: "tab:green", 9: "tab:blue"}
    for ax, family in zip(axes, families):
        for band, color in tones.items():
            for kind, (style, label) in STYLE.items():
                rows = [results["agreement"][f"{family}|{d}"][kind][band] for d in divisors]
                m, lo, hi = (np.array([r[k] for r in rows]) for k in ("mean", "min", "max"))
                ax.errorbar(x, m, yerr=[m - lo, hi - m], fmt=style, ms=3, lw=1, capsize=2, color=color,
                            label=f"band {band}, {label}" if family == "PPMI-SVD" else None)
        ax.set(xscale="log", xlabel="words of text of each run")
        ax.set_title(family, fontsize=8)
        ax.grid(alpha=0.25, which="both")
    axes[0].set_ylabel("agreement of two runs\n(correlation of the log-ranks)")
    axes[0].legend(fontsize=5, loc="lower right")
    save(fig, "floor_size")


def ranks(results: dict, families: dict, divisors: list[int]) -> None:
    """How far two runs put one neighbour of a word: the factor between its two ranks (exp of the mean absolute difference of ln rank),
    against the mean rank of the neighbour in the vocabulary of 30,000 words, with the bootstrap 95% interval over the query words.
    One panel per family, for the smallest, a middle and the largest size of text; solid lines two seeds on one piece, dashed lines
    two pieces."""
    shown = sorted({divisors[0], divisors[len(divisors) // 2], divisors[-1]}, reverse=True)
    colors = colors_of(divisors)
    fig, axes = plt.subplots(1, len(families), figsize=(6.5, 3.0), sharey=True)
    for ax, family in zip(axes, families):
        for d in shown:
            for kind, (style, label) in STYLE.items():
                c = results["movement"][f"{family}|{d}"][kind]
                ax.plot(c["rank"], np.exp(c["mean"]), style[1:] if kind == "piece" else "-", color=colors[d], lw=1.2,
                        label=f"{words_label(results['words'][str(d)])} words, {label}" if family == "PPMI-SVD" else None)
                ax.fill_between(c["rank"], np.exp(c["ci"][0]), np.exp(c["ci"][1]), color=colors[d], alpha=0.25, lw=0)
        ax.set(xscale="log", yscale="log", xlabel="mean rank of the neighbour in the two runs")
        ax.set_title(family, fontsize=8)
        ax.grid(alpha=0.25, which="both")
    axes[0].set_ylabel("typical factor between the ranks\nof a neighbour in two runs")
    axes[0].legend(fontsize=5, loc="upper right")
    save(fig, "floor_ranks")
