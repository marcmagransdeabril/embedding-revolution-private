"""A curved space, second run: Poincare GloVe (Tifrea et al. 2019) on the toy corpus (`regent` covers `king` and `queen`) and on the large hierarchy world, trained with Riemannian optimizers on the ball (rescaled gradient with a retraction or the exponential map, RAdagrad),
with h(x) = x^2/2 or cosh^2, several dimensions and initialisations, and the same loss with the Euclidean distance as a control. The old script `poincare_glove_world.py` is the first run."""
import numpy as np
import torch

from utils import HIERARCHY_WORLD_LARGE, TOY_CORPUS, bootstrap_interval, cooccurrence
from gaussian_world_large import LARGE_PAIRS, TOY_PAIRS

torch.set_num_threads(1)
X_MAX, ALPHA, EPS = 5.0, 0.75, 1e-5
WORLDS = {"toy": (TOY_CORPUS, TOY_PAIRS), "large": (HIERARCHY_WORLD_LARGE, LARGE_PAIRS)}


def poincare(x, y):
    """Poincare distance between the rows of x (S,V,d) and of y (S,V,d): (S,V,V)."""
    diff = ((x[:, :, None, :] - y[:, None, :, :]) ** 2).sum(-1)
    arg = 1 + 2 * diff / ((1 - (x ** 2).sum(-1))[:, :, None] * (1 - (y ** 2).sum(-1))[:, None, :])
    return torch.acosh(torch.clamp(arg, min=1 + 1e-7))


def euclid(x, y):
    return torch.sqrt(((x[:, :, None, :] - y[:, None, :, :]) ** 2).sum(-1) + 1e-12)


def mobius_add(x, y):
    """x (+) y in the ball (curvature -1), rowwise."""
    xy, x2, y2 = (x * y).sum(-1, keepdim=True), (x * x).sum(-1, keepdim=True), (y * y).sum(-1, keepdim=True)
    return ((1 + 2 * xy + y2) * x + (1 - x2) * y) / (1 + 2 * xy + x2 * y2)


def expmap(x, v):
    """Exponential map at x of the tangent vector v (the Euclidean coordinates of v)."""
    lam = 2 / (1 - (x * x).sum(-1, keepdim=True))
    n = v.norm(dim=-1, keepdim=True).clamp(min=1e-12)
    return mobius_add(x, torch.tanh(lam * n / 2) * v / n)


def project(x):
    n = x.norm(dim=-1, keepdim=True).clamp(min=1e-12)
    return x * torch.clamp((1 - EPS) / n, max=1.0)


class Config:
    """space: 'poincare' | 'euclid'. h: 'sq' (x^2/2) | 'cosh2'. opt: 'rsgd' (retraction by projection) | 'rsgd_exp' (exponential map) | 'radagrad' | 'adam' (Euclidean control, or Adam on the ball with projection).
    init: scale of the uniform initialisation of the vectors; lr_end: final learning rate of a cosine schedule (None = constant); burn: share of the steps at lr/10 at the start."""
    def __init__(self, space="poincare", h="sq", d=2, opt="rsgd", init=1e-3, lr=0.5, lr_end=None, burn=0.0, steps=3000):
        self.__dict__.update(locals())
        del self.__dict__["self"]

    def label(self):
        return f"{self.space:8s} h={self.h:5s} d={self.d:<2d} {self.opt:9s} init={self.init:g} lr={self.lr:g}->{self.lr_end if self.lr_end is not None else self.lr:g} burn={self.burn:g} steps={self.steps}"


def build(sentences):
    vocab, counts = cooccurrence([s.split() for s in sentences], window=1)
    X = torch.tensor(counts, dtype=torch.float64)
    seen = X > 0
    logx = torch.log(torch.where(seen, X, torch.ones_like(X)))
    weight = torch.clamp((X / X_MAX) ** ALPHA, max=1.0) * seen
    freq = counts.sum(1)
    return vocab, {w: i for i, w in enumerate(vocab)}, logx, weight, freq


def train(sentences, cfg: Config, seeds: int):
    """`seeds` independent runs at once; returns the word vectors (seeds, V, d) and the context vectors."""
    vocab, idx, logx, weight, freq = build(sentences)
    V, S = len(vocab), seeds
    g = torch.Generator().manual_seed(0)
    dt = torch.float64
    u = ((torch.rand(S, V, cfg.d, generator=g, dtype=dt) * 2 - 1) * cfg.init).requires_grad_()
    ut = ((torch.rand(S, V, cfg.d, generator=g, dtype=dt) * 2 - 1) * cfg.init).requires_grad_()
    b = torch.zeros(S, V, dtype=dt, requires_grad=True)
    bt = torch.zeros(S, V, dtype=dt, requires_grad=True)
    manifold = cfg.space == "poincare" and cfg.opt != "adam"
    if not manifold:
        opt = torch.optim.Adam([u, ut, b, bt], lr=cfg.lr)
    else:
        opt = torch.optim.SGD([b, bt], lr=cfg.lr)
        acc = [torch.zeros(S, V, 1, dtype=dt), torch.zeros(S, V, 1, dtype=dt)]
    n_pairs = float((weight > 0).sum())
    for step in range(cfg.steps):
        lr = cfg.lr if cfg.lr_end is None else cfg.lr_end + 0.5 * (cfg.lr - cfg.lr_end) * (1 + np.cos(np.pi * step / cfg.steps))
        if step < cfg.burn * cfg.steps:
            lr = lr / 10
        for gr in opt.param_groups:
            gr["lr"] = lr
        dist = poincare(u, ut) if cfg.space == "poincare" else euclid(u, ut)
        dist = dist.clamp(max=8.0)
        hd = dist ** 2 / 2 if cfg.h == "sq" else torch.cosh(dist) ** 2
        loss = (weight * (-hd + b[:, :, None] + bt[:, None, :] - logx) ** 2).sum() / n_pairs
        opt.zero_grad()
        u.grad = ut.grad = None
        loss.backward()
        with torch.no_grad():
            if manifold:
                for k, p in enumerate([u, ut]):
                    r2 = (p * p).sum(-1, keepdim=True)
                    ge = p.grad
                    if cfg.opt == "radagrad":
                        acc[k] += (1 - r2) ** 2 / 4 * (ge * ge).sum(-1, keepdim=True)
                        step_v = -lr * (1 - r2) ** 2 / 4 * ge / torch.sqrt(acc[k] + 1e-8)
                    else:
                        step_v = -lr * (1 - r2) ** 2 / 4 * ge
                    p.copy_(project(expmap(p, step_v)) if cfg.opt == "rsgd_exp" else project(p + step_v))
        opt.step()
    return u.detach(), ut.detach(), vocab, idx, freq


def einstein_midpoint(x):
    """Label-free centre of the points x (V,d) of the ball: the Einstein midpoint (closed form in the Klein model), close to the Frechet mean."""
    k = 2 * x / (1 + (x * x).sum(-1, keepdim=True))
    gam = 1 / torch.sqrt(1 - (k * k).sum(-1, keepdim=True)).clamp(min=1e-9)
    m = (gam * k).sum(0) / gam.sum()
    return m / (1 + torch.sqrt(1 - (m * m).sum()))


def measures(x, space):
    """Per word, for one run x (V,d): the distance from the centre of the cloud (Euclid: centroid; Poincare: the origin after moving the Einstein midpoint there, hyperbolic distance 2 atanh|x|),
    the raw radius (norm of the vector), the mean distance to the other words divided by its mean over the words (< 1: more central than average)."""
    if space == "poincare":
        raw = x.norm(dim=-1)
        c = einstein_midpoint(x)
        centred = mobius_add((-c)[None, :].expand_as(x), x)
        cen = 2 * torch.atanh(centred.norm(dim=-1).clamp(max=1 - 1e-9))
        dm = poincare(x[None], x[None])[0]
    else:
        raw = x.norm(dim=-1)
        cen = (x - x.mean(0)).norm(dim=-1)
        dm = euclid(x[None], x[None])[0]
    V = len(x)
    central = dm.sum(1) / (V - 1)
    return raw.numpy(), cen.numpy(), (central / central.mean()).numpy()


def run(world, cfg, seeds):
    sents, word_pairs = WORLDS[world]
    u, ut, vocab, idx, freq = train(sents, cfg, seeds)
    rows = []
    for s in range(seeds):
        raw, cen, cent = measures(u[s], cfg.space)
        g = np.array([idx[a] for a, _ in word_pairs]); m = np.array([idx[b] for _, b in word_pairs])
        rows.append(dict(raw=raw, cen=cen, cent=cent,
                         gap_cen=float(np.mean(cen[g] - cen[m])), gap_cent=float(np.mean(cent[g] - cent[m])),
                         near_cen=float(np.mean(cen[g] < cen[m])), near_cent=float(np.mean(cent[g] < cent[m])),
                         meanraw=float(raw.mean()), rho=float(np.corrcoef(np.argsort(np.argsort(cen)), np.argsort(np.argsort(freq)))[0, 1]),
                         finite=bool(np.isfinite(raw).all())))
    return vocab, idx, rows


def fmt(x):
    m, lo, hi = bootstrap_interval(np.array(x))
    return f"{float(m):+.2f} [{float(lo):+.2f},{float(hi):+.2f}]"


def line(world, cfg, seeds):
    vocab, idx, rows = run(world, cfg, seeds)
    col = lambda k: [r[k] for r in rows]
    return (f"{world:5s} {cfg.label()} | gap(general-member) of distance from centre {fmt(col('gap_cen'))}  share of pairs with the general word nearer {fmt(col('near_cen'))}  "
            f"gap of centrality {fmt(col('gap_cent'))}  mean raw radius {np.mean(col('meanraw')):.2f}  rho(centre distance, freq) {fmt(col('rho'))}")


if __name__ == "__main__":
    SEEDS = 5
    print("gap = distance of the general word from the centre of the cloud minus that of its member, mean over (general, member) pairs (< 0: the general word is nearer the centre);")
    print("near = share of pairs with the general word nearer; intervals: 95% bootstrap over seeds; the 'centre' is the Einstein midpoint (Poincare) or the centroid (Euclid).")
    cfgs = [Config("poincare", "sq", 2, "rsgd", 0.1, 0.5), Config("poincare", "sq", 5, "radagrad", 0.1, 0.1), Config("poincare", "cosh2", 2, "rsgd", 0.1, 0.05),
            Config("euclid", "sq", 2, "adam", 0.1, 0.02), Config("euclid", "sq", 5, "adam", 0.1, 0.02)]
    for world in ["toy", "large"]:
        for cfg in cfgs:
            print(line(world, cfg, SEEDS))
    # only what holds: in the large world the general word is never nearer the centre with the retraction optimizer; in the toy corpus it is farther on average over the seeds
    # (with two members the pairs are few, and in 30% of the pairs and seeds the general word is nearer)
    assert all(r["near_cen"] == 0 for r in run("large", cfgs[0], SEEDS)[2])
    assert np.mean([r["gap_cen"] for r in run("toy", cfgs[0], SEEDS)[2]]) > 0
