"""A word as a distribution: Word2Gauss on the toy corpus, in which `sovereign` covers `king` and `queen` (initial run: the same Gaussian is the word and the context)."""
import numpy as np
import torch

from utils import TOY_CORPUS, cooccurrence

torch.set_num_threads(1)
D, STEPS, MARGIN, SEEDS = 2, 3000, 1.0, 5
LO, HI = 0.1, 5.0  # bounds of the variance of every coordinate, as in the paper's constraints on the covariance

vocab, counts = cooccurrence([line.split() for line in TOY_CORPUS], window=1)
index = {w: i for i, w in enumerate(vocab)}
V = len(vocab)
pairs = [(w, c) for w in range(V) for c in range(V) for _ in range(int(counts[w, c]))]  # every pair of the text, as often as it occurs
w_idx = torch.tensor([p[0] for p in pairs])
c_idx = torch.tensor([p[1] for p in pairs])


def variances(raw: torch.Tensor) -> torch.Tensor:
    return LO + (HI - LO) * torch.sigmoid(raw)


def log_kernel(mu_a, var_a, mu_b, var_b):
    """Symmetric energy: log of the expected likelihood kernel, a Gaussian in the difference of the means with variance var_a + var_b (diagonal)."""
    var = var_a + var_b
    return -0.5 * (((mu_a - mu_b) ** 2) / var + torch.log(var)).sum(-1)


def kl(mu_p, var_p, mu_q, var_q):
    """KL(N_p || N_q) for diagonal Gaussians."""
    return 0.5 * (var_p / var_q + (mu_q - mu_p) ** 2 / var_q - 1 + torch.log(var_q / var_p)).sum(-1)


def train(seed: int):
    g = torch.Generator().manual_seed(seed)
    mu = (0.5 * torch.randn(V, D, generator=g)).requires_grad_()
    raw = torch.zeros(V, D, requires_grad=True)
    opt = torch.optim.Adam([mu, raw], lr=0.01)
    for _ in range(STEPS):
        opt.zero_grad()
        neg = torch.randint(0, V, (len(pairs),), generator=g)  # one noise context for each real pair
        var = variances(raw)
        pos_e = log_kernel(mu[w_idx], var[w_idx], mu[c_idx], var[c_idx])
        neg_e = log_kernel(mu[w_idx], var[w_idx], mu[neg], var[neg])
        loss = torch.clamp(MARGIN - pos_e + neg_e, min=0).mean()
        loss.backward()
        opt.step()
    return mu.detach(), variances(raw.detach())


if __name__ == "__main__":
    words = ["sovereign", "king", "queen"]
    widths = {w: [] for w in words}
    kl_down, kl_up = {w: [] for w in words[1:]}, {w: [] for w in words[1:]}
    for seed in range(SEEDS):
        mu, var = train(seed)
        for w in words:
            widths[w].append(float(var[index[w]].mean()))
        for m in words[1:]:
            a, b = index["sovereign"], index[m]
            kl_down[m].append(float(kl(mu[b], var[b], mu[a], var[a])))  # KL(member || sovereign): small if the member lies inside sovereign
            kl_up[m].append(float(kl(mu[a], var[a], mu[b], var[b])))    # KL(sovereign || member)
    print(f"mean variance of a coordinate, over {SEEDS} seeds (mean [min, max])")
    for w in words:
        x = np.array(widths[w])
        print(f"  {w:7s} {x.mean():.2f} [{x.min():.2f}, {x.max():.2f}]")
    print("KL divergences between a member and sovereign (mean [min, max])")
    for m in words[1:]:
        d, u = np.array(kl_down[m]), np.array(kl_up[m])
        print(f"  KL({m} || sovereign) = {d.mean():.2f} [{d.min():.2f}, {d.max():.2f}]   KL(sovereign || {m}) = {u.mean():.2f} [{u.min():.2f}, {u.max():.2f}]")
