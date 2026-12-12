"""A word as a distribution, second run: Word2Gauss (Vilnis and McCallum 2015) on the two hierarchy worlds, with the energies (expected likelihood kernel, -KL in both directions), the hard
bounds on the covariance and on the means of the paper, full-corpus or sampled-sentence training, and a test of the frequency artefact. The old script `gaussian_world.py` is the first run."""
import sys

import numpy as np
import torch

from utils import HIERARCHY_TREE, HIERARCHY_WORLD, HIERARCHY_WORLD_LARGE, bootstrap_interval, cooccurrence, hierarchy_world_large

torch.set_num_threads(1)

TOY_PAIRS = [("animal", m) for m in ["cat", "dog", "bird"]]  # (general, member)
LARGE_PAIRS = ([("animal", g) for g in HIERARCHY_TREE["animal"]]
               + [("animal", m) for ms in HIERARCHY_TREE["animal"].values() for m in ms]
               + [(g, m) for g, ms in HIERARCHY_TREE["animal"].items() for m in ms])
WORLDS = {"toy": (HIERARCHY_WORLD, TOY_PAIRS), "large": (HIERARCHY_WORLD_LARGE, LARGE_PAIRS)}


def log_kernel(mu_a, var_a, mu_b, var_b):
    """Symmetric energy: log of the expected likelihood kernel (diagonal covariances)."""
    var = var_a + var_b
    return -0.5 * (((mu_a - mu_b) ** 2) / var + torch.log(var)).sum(-1)


def kl(mu_p, var_p, mu_q, var_q):
    """KL(N_p || N_q), diagonal covariances: small when p lies inside q."""
    return 0.5 * (var_p / var_q + (mu_q - mu_p) ** 2 / var_q - 1 + torch.log(var_q / var_p)).sum(-1)


class Config:
    """energy: 'el' | 'kl_in' (E(w,c) = -KL(c||w): the context lies inside the word) | 'kl_out' (E = -KL(w||c)).
    pairs: 'sym' (the pairs within one word on each side, as in word2vec) | 'fwd' (only the context that follows the word).
    batch: None = all pairs of the corpus at every step, else the number of sentences sampled at every step.
    shared: the context of a pair uses the Gaussian of the word itself (the paper does it for the -KL energy) or a separate one.
    negatives: 'uniform' over the vocabulary | 'unigram' (count^0.75). lo, hi: bounds of every variance; norm: bound on |mu| (None = no bound)."""
    def __init__(self, energy="el", d=2, pairs="sym", batch=None, shared=True, negatives="uniform", lo=0.1, hi=5.0, norm=None,
                 steps=3000, lr=0.01, margin=1.0, init_var=1.0, opt="adam"):
        self.__dict__.update(locals())
        del self.__dict__["self"]

    def label(self):
        return (f"{self.energy:6s} d={self.d:<2d} {self.pairs:3s} {'full' if self.batch is None else 'samp'} {'shared' if self.shared else 'separ '} "
                f"{self.negatives:7s} var[{self.lo:g},{self.hi:g}] |mu|<={self.norm if self.norm else 'inf'} {self.opt}")


def build(sentences: list[str], pairs: str):
    """Vocabulary, index of the words, (w, c) of every pair of the corpus (window 1) and the sentence of each pair."""
    sents = [s.split() for s in sentences]
    vocab = sorted({w for s in sents for w in s})
    idx = {w: i for i, w in enumerate(vocab)}
    w_, c_, s_ = [], [], []
    for k, s in enumerate(sents):
        for i, w in enumerate(s):
            for j in ([i + 1] if pairs == "fwd" else [i - 1, i + 1]):
                if 0 <= j < len(s):
                    w_.append(idx[w]); c_.append(idx[s[j]]); s_.append(k)
    freq = np.zeros(len(vocab))
    for s in sents:
        for w in s:
            freq[idx[w]] += 1
    return vocab, idx, torch.tensor(w_), torch.tensor(c_), torch.tensor(s_), len(sents), freq


def energy(cfg, mw, vw, mc, vc):
    if cfg.energy == "el":
        return log_kernel(mw, vw, mc, vc)
    if cfg.energy == "kl_in":
        return -kl(mc, vc, mw, vw)
    return -kl(mw, vw, mc, vc)


def train(sentences, cfg: Config, seed: int):
    """Returns the word Gaussians (mu, var) and the context ones (equal to the word ones if shared)."""
    vocab, idx, wi, ci, si, n_sent, freq = build(sentences, cfg.pairs)
    V = len(vocab)
    g = torch.Generator().manual_seed(seed)
    mu = (0.5 * torch.randn(V, cfg.d, generator=g)).requires_grad_()
    var = torch.full((V, cfg.d), cfg.init_var).requires_grad_()
    params = [mu, var]
    if not cfg.shared:
        mu_c = (0.5 * torch.randn(V, cfg.d, generator=g)).requires_grad_()
        var_c = torch.full((V, cfg.d), cfg.init_var).requires_grad_()
        params += [mu_c, var_c]
    else:
        mu_c, var_c = mu, var
    opt = (torch.optim.Adam(params, lr=cfg.lr) if cfg.opt == "adam" else torch.optim.Adagrad(params, lr=cfg.lr))
    p_neg = torch.tensor(freq ** (0.75 if cfg.negatives == "unigram" else 0.0), dtype=torch.float)
    for _ in range(cfg.steps):
        if cfg.batch is None:
            w, c = wi, ci
        else:
            chosen = torch.randperm(n_sent, generator=g)[:cfg.batch]
            keep = torch.isin(si, chosen)
            w, c = wi[keep], ci[keep]
        neg = torch.multinomial(p_neg, len(w), replacement=True, generator=g)
        opt.zero_grad()
        pos_e = energy(cfg, mu[w], var[w], mu_c[c], var_c[c])
        neg_e = energy(cfg, mu[w], var[w], mu_c[neg], var_c[neg])
        loss = torch.clamp(cfg.margin - pos_e + neg_e, min=0).mean()
        loss.backward()
        opt.step()
        with torch.no_grad():  # the hard constraints of the paper (Section 5.4): clip the diagonal, rescale the means
            for v in ([var] if cfg.shared else [var, var_c]):
                v.clamp_(cfg.lo, cfg.hi)
            if cfg.norm:
                for m in ([mu] if cfg.shared else [mu, mu_c]):
                    n = m.norm(dim=1, keepdim=True).clamp(min=1e-12)
                    m.mul_(torch.clamp(cfg.norm / n, max=1.0))
    return (mu.detach(), var.detach()), (mu_c.detach(), var_c.detach()), vocab, idx, freq


def evaluate(gauss, idx, freq, word_pairs):
    """Per run: mean log-variance of every word, mean over (general, member) pairs of the difference of log-widths,
    accuracy of the asymmetric score over the pairs (-KL(member || general) > -KL(general || member)), Spearman of log-variance with log-frequency."""
    mu, var = gauss
    logv = var.log().mean(1).numpy()
    gaps, acc = [], []
    for g_, m_ in word_pairs:
        a, b = idx[g_], idx[m_]
        gaps.append(logv[a] - logv[b])
        acc.append(float(-kl(mu[b], var[b], mu[a], var[a]) > -kl(mu[a], var[a], mu[b], var[b])))
    ranks = lambda x: np.argsort(np.argsort(x))
    rho = float(np.corrcoef(ranks(logv), ranks(freq))[0, 1])
    return logv, float(np.mean(gaps)), float(np.mean(acc)), rho


def run(world: str, cfg: Config, seeds: int, sentences=None):
    """Statistics over the seeds: (gap, accuracy, rho, logv per word) arrays of shape (seeds, ...)."""
    sents, word_pairs = WORLDS[world]
    sents = sentences or sents
    out = []
    for seed in range(seeds):
        gauss, _, vocab, idx, freq = train(sents, cfg, seed)
        out.append(evaluate(gauss, idx, freq, word_pairs))
    logv = np.array([o[0] for o in out])
    return vocab, idx, logv, np.array([o[1] for o in out]), np.array([o[2] for o in out]), np.array([o[3] for o in out])


def fmt(x):
    m, lo, hi = bootstrap_interval(x)
    return f"{float(m):+.2f} [{float(lo):+.2f},{float(hi):+.2f}]"


def line(world, cfg, seeds):
    vocab, idx, logv, gap, acc, rho = run(world, cfg, seeds)
    return (f"{world:5s} {cfg.label()} | gap(general-member) {fmt(gap)}  acc {fmt(acc)}  rho(var,freq) {fmt(rho)}  "
            f"animal>all-members in {int((gap > 0).sum())}/{seeds} seeds")


if __name__ == "__main__":
    SEEDS = 5
    print("log-variance gap = log-width of the general word minus that of its member, mean over (general, member) pairs; acc = share of pairs where the -KL score ranks")
    print("'general covers member' above 'member covers general'; intervals: 95% bootstrap over seeds; rho = Spearman of the log-variance with the log-frequency of the word.")
    for world in ["toy", "large"]:
        for cfg in [Config("el"), Config("kl_in"), Config("kl_out")]:
            print(line(world, cfg, SEEDS))
