"""The figures of the section "A Gallery of Neighbours" (see gallery.py, which computes what they show). Each one is drawn at the width of
the text block of the book (6.5 inches), so that its type is the size it will be printed at. Nothing is computed here."""
from __future__ import annotations

import textwrap

import matplotlib
import matplotlib.colors

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import utils

CONTRASTS = [("synonym_vs_neither", "synonym pair nearer\nthan a pair of neither"),
             ("antonym_vs_neither", "antonym pair nearer\nthan a pair of neither"),
             ("synonym_vs_antonym", "synonym pair nearer\nthan an antonym pair")]


def save(fig, name: str) -> None:
    utils.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(utils.FIGURES / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def neighbours_gallery(vocab: list[str], counts: np.ndarray, queries, controls, neighbours: dict, rule: dict) -> None:
    """One query per frequency band, from the rarest to the most frequent, with its number of occurrences in the training text, its five
    nearest neighbours in each space, and five random words of the band."""
    names = list(neighbours)
    fig, ax = plt.subplots(figsize=(6.5, 7.0))
    ax.axis("off")
    columns = ["word\n(occurrences)"] + names + ["control: random\nwords of the band"]
    xs = np.linspace(0.0, 0.82, len(columns))
    for x, c in zip(xs, columns):
        ax.text(x, 1.0, c, fontweight="bold", fontsize=6, va="top")
    marks = {v: k for k, v in rule.items()}
    for r, q in enumerate(queries):
        y = 0.94 - r * 0.094
        cells = [f"{vocab[q]}  ({int(counts[q]):,})" + (f"\n[{marks[int(q)]}]" if int(q) in marks else "")]
        cells += [" ".join(vocab[i] for i in neighbours[n][q]) for n in names] + [" ".join(vocab[i] for i in controls[r])]
        for k, (x, c) in enumerate(zip(xs, cells)):
            ax.text(x, y, c if k == 0 else textwrap.fill(c, 17), fontsize=5.6, va="top")
    save(fig, "gallery_neighbours")


def null_distribution(curves: dict, centres: np.ndarray, dim: int) -> None:
    """Density of the cosine of all pairs of words in each space, against the normal law of two random directions in `dim` dimensions,
    whose standard deviation is 1 / sqrt(dim). A shuffled space has the same curve as the one it shuffles."""
    fig, ax = plt.subplots(figsize=(6.5, 2.8))
    width = 5 * 2 / len(centres)  # bins merged five at a time: the pairs are 4.5 x 10^8, so the curve is smooth
    x = centres.reshape(-1, 5).mean(axis=1)
    for name, hist in curves.items():
        coarse = hist.reshape(-1, 5).sum(axis=1)
        ax.plot(x, coarse / coarse.sum() / width, label=name, lw=1.2)
    ax.plot(x, np.exp(-x ** 2 * dim / 2) * np.sqrt(dim / (2 * np.pi)), "k--", lw=0.8, label=f"normal, sd 1/sqrt({dim})")
    ax.set_xlim(-0.5, 0.8)
    ax.set_xlabel("cosine of a random pair of words")
    ax.set_ylabel("density")
    ax.legend(fontsize=7)
    fig.tight_layout()
    save(fig, "gallery_null")


def cosine_by_class(curves: dict, centres: np.ndarray) -> None:
    """Density of the cosine of the synonym pairs, the antonym pairs and the pairs of neither, in each trained space."""
    fig, axes = plt.subplots(1, len(curves), figsize=(6.5, 2.6), sharex=True)
    for ax, (name, c) in zip(axes, curves.items()):
        for label, hist in c.items():
            coarse = hist.reshape(-1, 20).sum(axis=1)  # 100 bins of 0.02: the classes of a few hundred pairs are too noisy at 2000 bins
            ax.plot(centres.reshape(-1, 20).mean(axis=1), coarse / coarse.sum() / 0.02, label=label, lw=1.1)
        ax.set_title(name, fontsize=8)
        ax.set_xlim(-0.4, 1)
    for ax in axes:
        ax.set_xlabel("cosine")
    axes[0].set_ylabel("density")
    axes[0].legend(fontsize=6)
    fig.tight_layout()
    save(fig, "gallery_distributions")


def auc_bars(results: dict, names: list[str]) -> None:
    """The AUC of each contrast in each space (bootstrap interval over words), with the random models as nulls."""
    fig, ax = plt.subplots(figsize=(6.5, 3.3))
    width = 0.8 / len(names)
    for k, name in enumerate(names):
        row = results["spaces"][name]["auc"]
        points = np.array([row[c][0] for c, _ in CONTRASTS])
        errors = np.array([[row[c][0] - row[c][1], row[c][2] - row[c][0]] for c, _ in CONTRASTS]).T
        ax.bar(np.arange(3) + (k - (len(names) - 1) / 2) * width, points, width * 0.9, yerr=errors, capsize=1.5, label=name,
               color="lightgrey" if "random" in name else None, edgecolor="grey" if "random" in name else None)
    ax.axhline(0.5, color="black", lw=0.6, ls="--")
    ax.set_xticks(np.arange(3), [label for _, label in CONTRASTS], fontsize=7)
    ax.set(ylabel="Probability (0.5 = no difference)", ylim=(0, 1.12))
    ax.legend(fontsize=6, ncol=5, loc="upper center")
    save(fig, "gallery_auc")


def overlap_by_band(overlap: dict, size: int) -> None:
    """Mean percentage of the top-5 neighbours that two spaces have in common in each frequency band (band 0 the rarest words), as
    bars with the bootstrap interval over words. The bands are equal slices of `size` words sorted by frequency."""
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    width = 0.8 / len(overlap)
    for k, (pair, per_band) in enumerate(overlap.items()):
        mean, low, high = (np.array([b[i] for b in per_band]) for i in range(3))
        x = np.arange(len(mean)) + (k - (len(overlap) - 1) / 2) * width
        ax.bar(x, 100 * mean, width * 0.9, yerr=100 * np.array([mean - low, high - mean]), capsize=2, label=pair)
    step, n = size // len(mean) // 1000, len(mean)
    ax.set_xticks(range(n), [f"{b}\n{(n - 1 - b) * step}-{(n - b) * step}k" for b in range(n)], fontsize=7)
    ax.set(xlabel="frequency band, from the rarest to the most frequent words",
           ylabel="Percentage of top-5\nneighbours overlapping")
    ax.legend(fontsize=6)
    save(fig, "gallery_overlap")


def frequency_relations(rates: dict, names: list[str], total: str, mean_cosine: dict) -> None:
    """How many relations a pair of words holds, on average, by the frequency of its words. Top, by the rarer word of the pair; bottom,
    by the more frequent one. The stacked parts are the eight relations and add up to the black line, the average number of relations
    per pair (a pair that holds two counts twice). Per 1,000 pairs of the vocabulary. The bars on the black line are the bootstrap 95%
    interval over words of the total. Third panel: the mean cosine of the synonym pairs (solid), of the antonym pairs
    (dotted) and of the covered pairs that hold none (dashed), by the rarer word of the pair, in each space (bootstrap 95% interval over words)."""
    x = np.array(rates["count_of_bin"])
    colors = {n: plt.cm.tab10(k) for k, n in enumerate(names)}  # eight distinguishable relations; the groups of the next section are not drawn here
    fig, axes = plt.subplots(3, 1, figsize=(6.5, 8.6), sharex=True)
    axes[1].sharey(axes[0])  # the two relation panels share the scale of the y-axis, so that their heights can be compared
    for ax, (key, title) in zip(axes[:2], (("rarer", "rarer word of the pair"), ("more_frequent", "more frequent word of the pair"))):
        layers = [np.nan_to_num(np.array(rates[key][n])[:, 0]) * 1000 for n in names]
        ax.stackplot(x, layers, colors=[colors[n] for n in names], labels=names, lw=0.3, zorder=2)
        t = np.array(rates[key][total]) * 1000
        ax.errorbar(x, t[:, 0], yerr=[t[:, 0] - t[:, 1], t[:, 2] - t[:, 0]], color="black", lw=1.2, marker="o", ms=3, capsize=2.5,
                    label="all relations (stack), 95% interval", zorder=3)
        ax.set_xscale("log")
        ax.set_ylabel("relations per 1,000 pairs")
        ax.set_title(title, fontsize=8)
        ax.grid(alpha=0.25)
    ax = axes[2]
    for (name, m), color in zip(mean_cosine.items(), ("tab:blue", "tab:orange")):
        for key, style in (("synonyms", "-"), ("antonyms", ":"), ("unrelated", "--")):
            v = np.array(m[key])
            ax.fill_between(x, v[:, 1], v[:, 2], color=color, alpha=0.25, lw=0)
            ax.plot(x, v[:, 0], color=color, ls=style, lw=1.4, label=f"{name}, {key}")
    ax.set_xscale("log")
    ax.set_ylabel("mean cosine of the pairs")
    ax.set_title("rarer word of the pair", fontsize=8)
    ax.legend(fontsize=6, ncol=2)
    ax.grid(alpha=0.25)
    axes[2].set_xlabel("occurrences of the word in the text")
    axes[0].legend(fontsize=6, ncol=2, loc="upper left")
    fig.tight_layout()
    save(fig, "gallery_frequency")
