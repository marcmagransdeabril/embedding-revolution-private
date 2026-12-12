"""Poincare GloVe on the toy world with a hierarchy (initial run), against the same loss with the Euclidean distance."""
import numpy as np
import torch

from utils import HIERARCHY_WORLD, cooccurrence

torch.set_num_threads(1)
D, STEPS, SEEDS, X_MAX, ALPHA = 2, 4000, 5, 5.0, 0.75

vocab, counts = cooccurrence([line.split() for line in HIERARCHY_WORLD], window=1)
index = {w: i for i, w in enumerate(vocab)}
V = len(vocab)
X = torch.tensor(counts, dtype=torch.float64)
seen = X > 0
logx = torch.log(torch.where(seen, X, torch.ones_like(X)))
weight = torch.clamp((X / X_MAX) ** ALPHA, max=1.0) * seen


def to_ball(u: torch.Tensor) -> torch.Tensor:
    r = u.norm(dim=1, keepdim=True) + 1e-12
    return u / r * torch.tanh(r)  # any vector of R^D becomes a point of the open unit ball


def poincare(x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    diff = ((x[:, None, :] - y[None, :, :]) ** 2).sum(-1)
    arg = 1 + 2 * diff / ((1 - (x ** 2).sum(1))[:, None] * (1 - (y ** 2).sum(1))[None, :])
    return torch.acosh(torch.clamp(arg, min=1 + 1e-7))


def euclid(x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    return torch.sqrt(((x[:, None, :] - y[None, :, :]) ** 2).sum(-1) + 1e-12)


def train(seed: int, hyperbolic: bool) -> torch.Tensor:
    torch.manual_seed(seed)
    u = (0.1 * torch.randn(V, D, dtype=torch.float64)).requires_grad_()
    ut = (0.1 * torch.randn(V, D, dtype=torch.float64)).requires_grad_()
    b = torch.zeros(V, dtype=torch.float64, requires_grad=True)
    bt = torch.zeros(V, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([u, ut, b, bt], lr=0.02)
    for _ in range(STEPS):
        opt.zero_grad()
        if hyperbolic:
            d = poincare(to_ball(u), to_ball(ut))
        else:
            d = euclid(u, ut)
        h = d ** 2 / 2  # the direct correspondence with GloVe, h(x) = x^2 / 2
        loss = (weight * (-h + b[:, None] + bt[None, :] - logx) ** 2).sum()
        loss.backward()
        opt.step()
    with torch.no_grad():
        return to_ball(u) if hyperbolic else u.clone()


if __name__ == "__main__":
    words = ["animal", "cat", "dog", "bird"]
    for name, hyp in [("Poincare", True), ("Euclidean", False)]:
        norms = {w: [] for w in words}
        for seed in range(SEEDS):
            x = train(seed, hyp)
            centre = x.mean(0) if not hyp else torch.zeros(D, dtype=torch.float64)
            for w in words:
                norms[w].append(float((x[index[w]] - centre).norm()))
        print(f"{name}: distance of the word vector from the centre (mean [min, max] over {SEEDS} seeds)")
        for w in words:
            v = np.array(norms[w])
            print(f"  {w:7s} {v.mean():.2f} [{v.min():.2f}, {v.max():.2f}]")
