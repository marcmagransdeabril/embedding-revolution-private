"""Constructed examples for the Word2Gauss section (no training): four pairs of two-dimensional Gaussians with diagonal covariance, a word W and a context C, that show what the two
divergences and the cosine distance of the means do. Inclusion (narrow W at the centre of a wide C), a narrow W outside a wide C, two similar Gaussians close together, and two similar
Gaussians far apart. Each example is a row: the two Gaussians, then the integrand p log(p/q) of KL(W||C) and of KL(C||W). The numbers printed are those of the figure and are quoted in the text."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse

# (title, mean of W, variance of W, mean of C, variance of C); the variance is the same on both coordinates
CASES = [
    ("A. Narrow word inside a wide context", (4.3, 3.2), 0.1936, (4.0, 3.0), 14.2884),
    ("B. Narrow word outside a wide context", (8.5, 2.0), 0.25, (4.0, 3.0), 4.0),
    ("C. Similar Gaussians, close", (4.8, 3.4), 1.0, (4.0, 3.0), 1.0),
    ("D. Similar Gaussians, far apart", (-1.0, 5.0), 1.0, (4.0, 3.0), 1.0),
]
OUT = Path(__file__).resolve().parents[2] / "figures" / "origin_of_interior" / "gaussian_examples.png"


def kl(mu_p, var_p, mu_q, var_q) -> float:
    """KL(N_p || N_q) for Gaussians with the same variance on every coordinate (d = 2): the closed form of the chapter."""
    mu_p, mu_q = np.array(mu_p), np.array(mu_q)
    return float(0.5 * (2 * var_p / var_q + ((mu_q - mu_p) ** 2).sum() / var_q - 2 + 2 * np.log(var_q / var_p)))


def cosine_distance(a, b) -> float:
    a, b = np.array(a), np.array(b)
    return float(1 - a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def logpdf(x, mu, var):
    """Log density of a Gaussian with the same variance on both coordinates, on points x of shape (n, 2)."""
    return -((x - np.array(mu)) ** 2).sum(-1) / (2 * var) - np.log(2 * np.pi * var)


def main() -> None:
    gx, gy = np.meshgrid(np.linspace(-14, 22, 720), np.linspace(-12, 16, 560))  # integration grid, wider than the window shown so that the tails count
    grid = np.stack([gx, gy], -1).reshape(-1, 2)
    cell = (gx[0, 1] - gx[0, 0]) * (gy[1, 0] - gy[0, 0])

    def integrand(p, q):
        lp, lq = logpdf(grid, *p), logpdf(grid, *q)
        return (np.exp(lp) * (lp - lq)).reshape(gx.shape)

    rows = []
    for title, mw, vw, mc, vc in CASES:
        f, r = integrand((mw, vw), (mc, vc)), integrand((mc, vc), (mw, vw))
        k_f, k_r, cos_d = kl(mw, vw, mc, vc), kl(mc, vc, mw, vw), cosine_distance(mw, mc)
        assert abs(f.sum() * cell - k_f) < 0.02 * max(1, k_f) and abs(r.sum() * cell - k_r) < 0.02 * max(1, k_r), (title, f.sum() * cell, k_f, r.sum() * cell, k_r)
        print(f"{title:42s} KL(W||C) = {k_f:6.2f}   KL(C||W) = {k_r:6.2f}   cosine distance = {cos_d:.3f}")
        rows.append((title, mw, vw, mc, vc, f, r, k_f, k_r, cos_d))

    vmax = max(np.abs(x).max() for row in rows for x in row[5:7])
    norm = mcolors.SymLogNorm(linthresh=0.02, vmin=-vmax, vmax=vmax)  # symmetric log scale: the integrands span three orders of magnitude between the cases
    fig, axes = plt.subplots(len(rows), 3, figsize=(6.5, 2.0 * len(rows)), sharex=True, sharey=True, layout="constrained")
    im = None
    for i, (title, mw, vw, mc, vc, f, r, k_f, k_r, cos_d) in enumerate(rows):
        ax = axes[i, 0]
        for m, v, color in [(mc, vc, "tab:blue"), (mw, vw, "tab:orange")]:
            ax.add_patch(Ellipse(m, 4 * np.sqrt(v), 4 * np.sqrt(v), facecolor=color, alpha=0.3, edgecolor=color, linewidth=1.2))  # 2-sigma circle
            ax.plot(*m, "+", color=color)
            ax.annotate("", xy=m, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=color, lw=0.8, ls="--", shrinkA=0, shrinkB=0))  # vector of the mean, for the cosine
        ax.plot(0, 0, "ko", ms=2.5)
        ax.set_ylabel(title.split(".")[0], fontsize=9, fontweight="bold", rotation=0, labelpad=10)
        ax.set_title(f"{title[3:]}\ncosine distance = {cos_d:.2f}", fontsize=6.5, loc="left")
        for ax, z, text in [(axes[i, 1], f, rf"$D_{{KL}}(W\,\|\,C) = {k_f:.2f}$"), (axes[i, 2], r, rf"$D_{{KL}}(C\,\|\,W) = {k_r:.2f}$")]:
            im = ax.pcolormesh(gx, gy, z, cmap="RdBu_r", norm=norm, shading="auto", rasterized=True)
            ax.set_title(text, fontsize=7)
    for ax in axes.ravel():
        ax.set_aspect("equal")
        ax.set_xlim(-5, 13)
        ax.set_ylim(-5.5, 11.5)
        ax.tick_params(labelsize=5)
    axes[0, 0].plot([], [], color="tab:orange", lw=3, alpha=0.5, label="word W")
    axes[0, 0].plot([], [], color="tab:blue", lw=3, alpha=0.5, label="context C")
    axes[0, 0].legend(fontsize=5, loc="lower right", frameon=False)
    fig.colorbar(im, ax=axes, shrink=0.6, pad=0.02, label=r"$p(x)\,\log\,p(x)/q(x)$ (symmetric log scale)")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220, bbox_inches="tight")
    print("saved", OUT)


if __name__ == "__main__":
    main()
