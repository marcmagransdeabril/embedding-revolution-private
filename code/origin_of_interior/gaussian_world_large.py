"""A word as a distribution, second run: Word2Gauss (Vilnis and McCallum 2015) on the two hierarchy worlds, with the energies (expected likelihood kernel, -KL in both directions), the hard
bounds on the covariance and on the means of the paper, full-corpus or sampled-sentence training, and a test of the frequency artefact. The old script `gaussian_world.py` is the first run."""
import sys

import numpy as np
import torch

from utils import HIERARCHY_TREE, HIERARCHY_WORLD_LARGE, TOY_CORPUS, bootstrap_interval, cooccurrence, hierarchy_world_large

torch.set_num_threads(1)

TOY_PAIRS = [("sovereign", m) for m in ["king", "queen"]]  # (general, member)
LARGE_PAIRS = ([("animal", g) for g in HIERARCHY_TREE["animal"]]
               + [("animal", m) for ms in HIERARCHY_TREE["animal"].values() for m in ms]
               + [(g, m) for g, ms in HIERARCHY_TREE["animal"].items() for m in ms])
WORLDS = {"toy": (TOY_CORPUS, TOY_PAIRS), "large": (HIERARCHY_WORLD_LARGE, LARGE_PAIRS)}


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


def train(sentences, cfg: Config, seeds: int):
    """Trains `seeds` independent runs at once (a leading axis of size `seeds` on every parameter; the runs share nothing but the code).
    Returns the word Gaussians (mu, var), each of shape (seeds, V, d), the context ones, the vocabulary, its index and the frequencies."""
    vocab, idx, wi, ci, si, n_sent, freq = build(sentences, cfg.pairs)
    V, S, P = len(vocab), seeds, len(wi)
    g = torch.Generator().manual_seed(0)
    mu = (0.5 * torch.randn(S, V, cfg.d, generator=g)).requires_grad_()
    var = torch.full((S, V, cfg.d), cfg.init_var).requires_grad_()
    params = [mu, var]
    if not cfg.shared:
        mu_c = (0.5 * torch.randn(S, V, cfg.d, generator=g)).requires_grad_()
        var_c = torch.full((S, V, cfg.d), cfg.init_var).requires_grad_()
        params += [mu_c, var_c]
    else:
        mu_c, var_c = mu, var
    opt = torch.optim.Adam(params, lr=cfg.lr) if cfg.opt == "adam" else torch.optim.Adagrad(params, lr=cfg.lr)
    p_neg = torch.tensor(freq ** (0.75 if cfg.negatives == "unigram" else 0.0), dtype=torch.float)
    cdf = torch.cumsum(p_neg / p_neg.sum(), 0)
    for _ in range(cfg.steps):
        if cfg.batch is None:
            keep = torch.ones(S, P)
        else:  # for every run, the pairs of `batch` sentences chosen at random
            chosen = torch.rand(S, n_sent, generator=g).argsort(1)[:, :cfg.batch]
            keep = torch.zeros(S, n_sent).scatter_(1, chosen, 1.0)[:, si]
        neg = torch.searchsorted(cdf, torch.rand(S, P, generator=g)).clamp(max=V - 1)
        opt.zero_grad()
        pos_e = energy(cfg, mu[:, wi], var[:, wi], mu_c[:, ci], var_c[:, ci])
        neg_e = energy(cfg, mu[:, wi], var[:, wi], torch.gather(mu_c, 1, neg[..., None].expand(-1, -1, cfg.d)), torch.gather(var_c, 1, neg[..., None].expand(-1, -1, cfg.d)))
        loss = ((torch.clamp(cfg.margin - pos_e + neg_e, min=0) * keep).sum(1) / keep.sum(1)).sum()
        loss.backward()
        opt.step()
        with torch.no_grad():  # the hard constraints of the paper (Section 5.4): clip the diagonal, rescale the means
            for v in ([var] if cfg.shared else [var, var_c]):
                v.clamp_(cfg.lo, cfg.hi)
            if cfg.norm:
                for m in ([mu] if cfg.shared else [mu, mu_c]):
                    n = m.norm(dim=-1, keepdim=True).clamp(min=1e-12)
                    m.mul_(torch.clamp(cfg.norm / n, max=1.0))
    return (mu.detach(), var.detach()), (mu_c.detach(), var_c.detach()), vocab, idx, freq


def evaluate(gauss, idx, freq, word_pairs, types):
    """Per run: mean log-variance of every word, mean over (general, member) pairs of the difference of log-widths, accuracy of the asymmetric score over the pairs
    (-KL(member || general) > -KL(general || member)), Spearman correlation of the log-variance with the frequency over all words, and over the nouns (the words of the pairs)
    with the frequency and with the number of distinct contexts."""
    mu, var = gauss
    logv = var.log().mean(1).numpy()
    gaps, acc = [], []
    for g_, m_ in word_pairs:
        a, b = idx[g_], idx[m_]
        gaps.append(logv[a] - logv[b])
        acc.append(float(-kl(mu[b], var[b], mu[a], var[a]) > -kl(mu[a], var[a], mu[b], var[b])))
    ranks = lambda x: np.argsort(np.argsort(x))
    rho = lambda x, y: float(np.corrcoef(ranks(x), ranks(y))[0, 1])
    nouns = np.array(sorted({idx[w] for p in word_pairs for w in p}))
    return logv, float(np.mean(gaps)), float(np.mean(acc)), rho(logv, freq), rho(logv[nouns], freq[nouns]), rho(logv[nouns], types[nouns])


def run(world: str, cfg: Config, seeds: int, sentences=None):
    """Statistics over the seeds: (gap, accuracy, rho, logv per word) arrays of shape (seeds, ...)."""
    sents, word_pairs = WORLDS[world]
    sents = sentences or sents
    (mu, var), _, vocab, idx, freq = train(sents, cfg, seeds)
    _, counts = cooccurrence([s.split() for s in sents], window=1)
    types = (counts > 0).sum(1).astype(float)
    out = [evaluate((mu[s], var[s]), idx, freq, word_pairs, types) for s in range(seeds)]
    return vocab, idx, np.array([o[0] for o in out]), *[np.array([o[k] for o in out]) for k in range(1, 6)]


def fmt(x):
    m, lo, hi = bootstrap_interval(x)
    return f"{float(m):+.2f} [{float(lo):+.2f},{float(hi):+.2f}]"


def diversity_control(sentences: list[str], nouns: set[str] | None = None) -> list[str]:
    """Same nouns, same number of sentences and of distinct verbs for each noun, but the verbs of a noun are drawn at random among all verbs (no inclusion between nouns).
    Sentences are `the <noun> <verb> ...`; with `nouns`, only the sentences of those nouns change (the verb is the third word, the rest of the sentence stays)."""
    rng = np.random.default_rng(0)
    parsed = [s.split() for s in sentences]
    keep = [nouns is not None and p[1] not in nouns for p in parsed]
    verbs = sorted({p[2] for p, k in zip(parsed, keep) if not k})
    by_noun = {}
    for p, k in zip(parsed, keep):
        if not k:
            by_noun.setdefault(p[1], []).append(p[2])
    new_verb = {}
    for noun, vs in by_noun.items():
        distinct = list(dict.fromkeys(vs))
        new_verb[noun] = dict(zip(distinct, rng.choice(verbs, size=len(distinct), replace=False)))
    return [s if k else " ".join(p[:2] + [new_verb[p[1]][p[2]]] + p[3:]) for s, p, k in zip(sentences, parsed, keep)]


def line(world, cfg, seeds, sentences=None, name=None):
    vocab, idx, logv, gap, acc, rho, rho_nf, rho_nt = run(world, cfg, seeds, sentences)
    return (f"{name or world:16s} {cfg.label()} | gap {fmt(gap)}  acc {fmt(acc)}  rho(all,freq) {fmt(rho)}  rho(nouns,freq) {fmt(rho_nf)}  rho(nouns,types) {fmt(rho_nt)}  "
            f"gap>0 in {int((gap > 0).sum())}/{seeds}")


if __name__ == "__main__":
    SEEDS = 5
    print("gap = log-width of the general word minus that of its member, mean over (general, member) pairs (> 0: the general word is wider); acc = share of pairs where -KL ranks")
    print("'general covers member' above 'member covers general'; intervals: 95% bootstrap over seeds; rho: Spearman of the log-variance with the frequency / the number of distinct contexts.")
    shared = [Config(e, d=5) for e in ["el", "kl_in", "kl_out"]]
    separate = Config("el", d=5, shared=False)
    for world in ["toy", "large"]:
        for cfg in shared + [separate]:
            print(line(world, cfg, SEEDS))
    print("controls with separate context Gaussians: general sentences copied 6 times (leaves once); verbs of every noun drawn at random, no inclusion between nouns")
    print(line("large", separate, SEEDS, hierarchy_world_large(1, 6), "large leaf1 gen6"))
    print(line("large", separate, SEEDS, diversity_control(HIERARCHY_WORLD_LARGE), "large div-control"))
    print(line("toy", separate, SEEDS, diversity_control(TOY_CORPUS, {"king", "queen", "sovereign"}), "toy div-control"))
    # only what holds with margin: the first run does not reproduce, the separate-context variant widens the general words but also does so without any hierarchy
    _, _, _, gap, acc, *_ = run("toy", shared[0], SEEDS)
    assert (gap < 0).all(), "shared EL on the toy world: animal is narrower than its members"
    _, _, _, gap, acc, *_ = run("large", separate, SEEDS)
    assert (gap > 0).all() and acc.mean() > 0.9
    _, _, _, gap_c, acc_c, *_ = run("large", separate, SEEDS, diversity_control(HIERARCHY_WORLD_LARGE))
    assert (gap_c > 0).all(), "the widening does not need the hierarchy"
