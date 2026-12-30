"""NOTE: copy kept with the notes. It imports `gaussian_world_large` and `utils` from `code/origin_of_interior/`, so run it from there (copy it back, or set PYTHONPATH to that folder).

Word2Gauss with a softmax loss over the contexts, compared with the hinge loss of the paper (an experiment, not used in the text).

Both use the expected likelihood energy E(w, c) = log of the integral of the product of the word Gaussian and the context Gaussian (separate context Gaussians, window of one word on each side, same
bounds, optimizer and steps as `gaussian_world_large.py`). The hinge asks an observed pair to beat a noise pair by a margin. The softmax makes the overlap a distribution over the contexts,
P(c | w) = exp E(w, c) / sum over c' of exp E(w, c'), and minimizes -log P(c | w) over the observed pairs, the cross-entropy of the language model. Reports, for the toy and the large hierarchy worlds,
the same statistics as `gaussian_world_large.py`, plus the KL divergences of the pair (sovereign, king) and of the controls of the toy world."""
import numpy as np
import torch

from gaussian_world_large import WORLDS, Config, build, diversity_control, evaluate, fmt, kl, log_kernel, train
from utils import HIERARCHY_WORLD_LARGE, TOY_CORPUS, cooccurrence

torch.set_num_threads(1)
SEEDS = 5


def train_softmax(sentences, cfg: Config, seeds: int):
    """Same parameters, bounds and optimizer as `train`, with the loss -log P(c | w) of the softmax of the energy over all the contexts."""
    vocab, idx, wi, ci, _, _, _ = build(sentences, cfg.pairs)
    V, S = len(vocab), seeds
    g = torch.Generator().manual_seed(0)
    mu = (0.5 * torch.randn(S, V, cfg.d, generator=g)).requires_grad_()
    var = torch.full((S, V, cfg.d), cfg.init_var).requires_grad_()
    mu_c = (0.5 * torch.randn(S, V, cfg.d, generator=g)).requires_grad_()
    var_c = torch.full((S, V, cfg.d), cfg.init_var).requires_grad_()
    opt = torch.optim.Adam([mu, var, mu_c, var_c], lr=cfg.lr)
    for _ in range(cfg.steps):
        opt.zero_grad()
        scores = log_kernel(mu[:, :, None], var[:, :, None], mu_c[:, None], var_c[:, None])  # (S, V words, V contexts)
        logp = scores - torch.logsumexp(scores, dim=2, keepdim=True)
        loss = -logp[:, wi, ci].mean(1).sum()
        loss.backward()
        opt.step()
        with torch.no_grad():
            var.clamp_(cfg.lo, cfg.hi)
            var_c.clamp_(cfg.lo, cfg.hi)
    freq = np.zeros(V)
    for s in sentences:
        for w in s.split():
            freq[idx[w]] += 1
    return (mu.detach(), var.detach()), (mu_c.detach(), var_c.detach()), vocab, idx, freq


def summarize(label, world, sents, trainer, cfg):
    word_pairs = WORLDS[world][1]
    (mu, var), (mu_c, var_c), vocab, idx, freq = trainer(sents, cfg, SEEDS)
    _, counts = cooccurrence([s.split() for s in sents], window=1)
    types = (counts > 0).sum(1).astype(float)
    out = [evaluate((mu[s], var[s]), idx, freq, word_pairs, types) for s in range(SEEDS)]
    gap, acc, rho_f = (np.array([o[k] for o in out]) for k in (1, 2, 3))
    print(f"{world:6s} {label:22s} gap {fmt(gap)}  acc {fmt(acc)}  rho(all,freq) {fmt(rho_f)}  gap>0 in {int((gap > 0).sum())}/{SEEDS}")
    return (mu, var), (mu_c, var_c), vocab, idx


def toy_divergences(label, gauss, ctx, idx):
    """KL(word || context) and KL(context || word), with the word Gaussian of the first word and the context Gaussian of the second, mean over seeds."""
    (mu, var), (mu_c, var_c) = gauss, ctx
    print(f"  {label}: KL(word || context)  KL(context || word), mean over {SEEDS} seeds")
    for a, b in [("king", "sovereign"), ("king", "queen"), ("dawn", "sovereign"), ("xqzv", "sovereign")]:
        i, j = idx[a], idx[b]
        f = np.array([float(kl(mu[s, i], var[s, i], mu_c[s, j], var_c[s, j])) for s in range(SEEDS)])
        r = np.array([float(kl(mu_c[s, j], var_c[s, j], mu[s, i], var[s, i])) for s in range(SEEDS)])
        print(f"    {a}-{b:10s} {f.mean():7.2f} [{f.min():.2f}, {f.max():.2f}]   {r.mean():7.2f} [{r.min():.2f}, {r.max():.2f}]")


if __name__ == "__main__":
    print("gap = log-width of the general word minus that of its member (> 0: the general word is wider); acc = share of (general, member) pairs with -KL(member||general) > -KL(general||member)")
    el = Config("el", d=5, shared=False)
    controls = {"toy": diversity_control(TOY_CORPUS, {"king", "queen", "sovereign"}), "large": diversity_control(HIERARCHY_WORLD_LARGE)}
    for world in ["toy", "large"]:
        sents = WORLDS[world][0]
        for label, trainer, cfg in [("hinge, EL (paper)", train, el), ("hinge, -KL (paper)", train, Config("kl_in", d=5)), ("softmax, EL", train_softmax, el)]:
            r = summarize(label, world, sents, trainer, cfg)
            if world == "toy":
                toy_divergences(label, r[0], r[1], r[3])
        for label, trainer, cfg in [("hinge, EL, control", train, el), ("softmax, EL, control", train_softmax, el)]:
            summarize(label, world, controls[world], trainer, cfg)
