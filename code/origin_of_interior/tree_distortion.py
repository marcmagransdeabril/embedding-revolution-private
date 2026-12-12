"""A curved space, question 2: embed a tree in a flat space and in the Poincare disk, by minimizing the relative error of its distances."""
import itertools

import numpy as np
import torch

torch.set_num_threads(1)

BRANCHING, DEPTH = 3, 4  # 1 + 3 + 9 + 27 + 81 = 121 nodes
STEPS, RESTARTS = 3000, 1


def tree_distances(b: int, depth: int) -> np.ndarray:
    """Shortest-path distances between the nodes of the complete tree with branching b."""
    parent, level = [-1], [0]
    frontier = [0]
    for _ in range(depth):
        nxt = []
        for p in frontier:
            for _ in range(b):
                parent.append(p)
                level.append(level[p] + 1)
                nxt.append(len(parent) - 1)
        frontier = nxt
    n = len(parent)
    ancestors = []
    for v in range(n):
        chain = [v]
        while parent[chain[-1]] != -1:
            chain.append(parent[chain[-1]])
        ancestors.append(chain)
    d = np.zeros((n, n))
    for u, v in itertools.combinations(range(n), 2):
        common = next(a for a in ancestors[u] if a in set(ancestors[v]))
        d[u, v] = d[v, u] = level[u] + level[v] - 2 * level[common]
    return d


def radial_layout(b: int, depth: int, dim: int, seed: int) -> np.ndarray:
    """Start from a layout of the tree: level l at radius l, the children of a node in the sector of their parent."""
    rng = np.random.default_rng(seed)
    pos = {0: (0.0, 2 * np.pi)}  # node -> angular sector
    coords = [np.zeros(dim)]
    nodes, children_of = [0], {}
    frontier = [0]
    count = 1
    for level in range(1, depth + 1):
        nxt = []
        for p in frontier:
            lo, hi = pos[p]
            width = (hi - lo) / b
            for k in range(b):
                v = count
                count += 1
                pos[v] = (lo + k * width, lo + (k + 1) * width)
                angle = (pos[v][0] + pos[v][1]) / 2
                c = np.zeros(dim)
                c[0], c[1] = level * np.cos(angle), level * np.sin(angle)
                coords.append(c + 0.01 * rng.standard_normal(dim))
                nxt.append(v)
        frontier = nxt
    return np.array(coords)


def poincare_distance(x: torch.Tensor) -> torch.Tensor:
    sq = (x ** 2).sum(1)
    diff = ((x[:, None, :] - x[None, :, :]) ** 2).sum(-1)
    arg = 1 + 2 * diff / ((1 - sq)[:, None] * (1 - sq)[None, :])
    return torch.acosh(torch.clamp(arg, min=1 + 1e-7))


def euclidean_distance(x: torch.Tensor) -> torch.Tensor:
    return torch.sqrt(((x[:, None, :] - x[None, :, :]) ** 2).sum(-1) + 1e-12)


def fit(target: np.ndarray, dim: int, hyperbolic: bool, seed: int, layout: bool) -> np.ndarray:
    """Embedded distances after minimizing the mean squared relative error, with a free global scale."""
    torch.manual_seed(seed)
    n = len(target)
    t = torch.tensor(target, dtype=torch.float64)
    mask = ~torch.eye(n, dtype=torch.bool)
    if layout:  # level l at radius l; in the disk a level is a hyperbolic distance of 2 (|u| is half of it) and the scale is 2
        u = torch.tensor(radial_layout(BRANCHING, DEPTH, dim, seed), dtype=torch.float64).requires_grad_()
        log_s = torch.tensor(float(np.log(2.0)) if hyperbolic else 0.0, dtype=torch.float64, requires_grad=True)
    else:
        u = (0.1 * torch.randn(n, dim, dtype=torch.float64)).requires_grad_()
        log_s = torch.zeros((), dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([u, log_s], lr=0.01)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    for _ in range(STEPS):
        opt.zero_grad()
        if hyperbolic:
            r = u.norm(dim=1, keepdim=True) + 1e-12
            x = u / r * torch.tanh(r)  # inside the unit disk
            d = poincare_distance(x)
        else:
            d = euclidean_distance(u)
        loss = (((d / torch.exp(log_s) - t) / t.clamp(min=1))[mask] ** 2).mean()
        loss.backward()
        opt.step()
        sched.step()
    with torch.no_grad():
        if hyperbolic:
            r = u.norm(dim=1, keepdim=True) + 1e-12
            d = poincare_distance(u / r * torch.tanh(r))
        else:
            d = euclidean_distance(u)
        return (d / torch.exp(log_s)).numpy()


def report(target: np.ndarray, emb: np.ndarray) -> tuple[float, float]:
    iu = np.triu_indices(len(target), 1)
    ratio = emb[iu] / target[iu]
    return float(np.mean(np.abs(ratio - 1))), float(ratio.max() / ratio.min())


target = tree_distances(BRANCHING, DEPTH)
print(f"complete tree, branching {BRANCHING}, depth {DEPTH}, {len(target)} nodes")
print(f"{'space':22s}{'mean relative error':>22s}{'worst-case distortion':>24s}")
results = {}
for name, dim, hyp in [("Euclidean, d=2", 2, False), ("Euclidean, d=3", 3, False), ("Euclidean, d=5", 5, False),
                       ("Euclidean, d=10", 10, False), ("Euclidean, d=20", 20, False), ("Poincare disk, d=2", 2, True)]:
    runs = [report(target, fit(target, dim, hyp, 0, True))] + [report(target, fit(target, dim, hyp, seed, False)) for seed in range(RESTARTS)]
    best = min(runs, key=lambda r: r[0])
    results[name] = best
    print(f"{name:22s}{best[0]:22.3f}{best[1]:24.2f}")
