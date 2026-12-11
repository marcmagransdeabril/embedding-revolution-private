"""The figures of the section "How Much a Model Disagrees With Itself" (see floor.py, which computes what they show). Each one is drawn at
the width of the text block of the book (6.5 inches). Nothing is computed here."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

FIGURES = Path(__file__).resolve().parents[2] / "figures" / "one_space_or_many"
STYLE = {"seed": ("o-", "same piece, two seeds"), "piece": ("s--", "two pieces")}


def save(fig, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def size_label(size: int) -> str:
    return f"{size / 1e6:g}M words"


def agreement(results: dict, families: dict, sizes: tuple) -> None:
    """Agreement of two runs on the ranking of the vocabulary, by frequency band of the query word (each band is 3,000 words of the
    vocabulary, from the rarest, band 0, to the most frequent, band 9; the ranks under the bands are in thousands). One panel per
    family; colour is the size of the pieces of text, solid lines are two seeds on one piece and dashed lines two pieces. The bars
    are the bootstrap 95% interval over words and the band is the range over the pairs of runs."""
    fig, axes = plt.subplots(1, len(families), figsize=(6.5, 3.0), sharey=True)
    x = np.arange(10)
    for ax, family in zip(axes, families):
        for color, size in zip(("tab:blue", "tab:orange"), sizes):
            for kind, (style, label) in STYLE.items():
                rows = results["agreement"][f"{family}|{size}"][kind]
                m = np.array([[r["mean"], *r["ci"]] for r in rows])
                ax.errorbar(x, m[:, 0], yerr=[m[:, 0] - m[:, 1], m[:, 2] - m[:, 0]], fmt=style, ms=3, lw=1, capsize=2, color=color,
                            label=f"{size_label(size)}, {label}")
                ax.fill_between(x, [r["min"] for r in rows], [r["max"] for r in rows], color=color, alpha=0.2, lw=0)
        ax.set_title(family, fontsize=8)
        ax.set_xticks(x, [f"{b}\n{(9 - b) * 3}-{(10 - b) * 3}k" for b in x], fontsize=6)
        ax.set_xlabel("frequency band of the query word\n(rank of the words in thousands)", fontsize=7)
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("agreement of two runs\n(correlation of the log-ranks)")
    axes[0].legend(fontsize=5.5, loc="lower right")
    save(fig, "floor_agreement")


def ranks(results: dict, families: dict, sizes: tuple) -> None:
    """How far two runs put one neighbour of a word: the factor between its two ranks (exp of the mean absolute difference of ln rank),
    against the mean rank of the neighbour, in the vocabulary of 30,000 words, with the bootstrap 95% interval over the query words. One panel per
    family; colour is the size of the pieces of text, solid lines two seeds on one piece, dashed lines two pieces."""
    fig, axes = plt.subplots(1, len(families), figsize=(6.5, 3.0), sharey=True)
    for ax, family in zip(axes, families):
        for color, size in zip(("tab:blue", "tab:orange"), sizes):
            for kind, (style, label) in STYLE.items():
                c = results["movement"][f"{family}|{size}"][kind]
                ax.plot(c["rank"], np.exp(c["mean"]), style[1:], color=color, lw=1.2, label=f"{size_label(size)}, {label}")
                ax.fill_between(c["rank"], np.exp(c["ci"][0]), np.exp(c["ci"][1]), color=color, alpha=0.2, lw=0)
        ax.set(xscale="log", yscale="log", xlabel="mean rank of the neighbour in the two runs")
        ax.set_title(family, fontsize=8)
        ax.grid(alpha=0.25, which="both")
    axes[0].set_ylabel("typical factor between the ranks\nof a neighbour in two runs")
    axes[0].legend(fontsize=5.5, loc="upper right")
    save(fig, "floor_ranks")
