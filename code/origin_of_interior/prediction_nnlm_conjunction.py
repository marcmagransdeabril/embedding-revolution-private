"""Learning by Predicting in Order, question 2: a second tiny world in which the next word depends on a conjunction of the two previous words.

The world has four sentences, each seen once: 'red red same', 'red blue diff', 'blue red diff', 'blue blue same' (two colours; the third
word says whether they are equal). Two start tokens <s> <s> and an end token </s> are added as in question 1. The first word is a fair coin
(1 bit), the second too (1 bit), the third is determined by the first two (0 bits), </s> is certain (0 bits): the entropy floor is 2 bits
for 4 predicted tokens, 0.5 bits per token. A model whose logits are a sum of a term of the first context word and a term of the second one
(no hidden layer) cannot tell 'equal' from 'different' (xor): at best it gives probability 1/2 to 'same' and 'diff' after every pair, and its loss is
3 bits for 4 tokens, 0.75 bits per token. A tanh hidden layer reaches the floor. A bag of words (sum of the two vectors) with tanh also
reaches it, because the rule is symmetric in the two words: this world does not show what word order adds."""
import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np
import torch
from torch import nn

from utils import bootstrap_interval

torch.set_num_threads(1)
LN2 = float(np.log(2))
SEEDS, D, H, STEPS, LR = range(5), 4, 8, 1000, 0.05
WORLD = ["red red same", "red blue diff", "blue red diff", "blue blue same"]
SENTENCES = [["<s>", "<s>"] + s.split() + ["</s>"] for s in WORLD]
VOCAB = sorted({w for s in SENTENCES for w in s})
INDEX = {w: i for i, w in enumerate(VOCAB)}
V = len(VOCAB)
PAIRS = [(s[i - 2], s[i - 1], s[i]) for s in SENTENCES for i in range(2, len(s))]
X = torch.tensor([[INDEX[a], INDEX[b]] for a, b, _ in PAIRS])
Y = torch.tensor([INDEX[c] for _, _, c in PAIRS])
FLOOR = 0.5  # bits per token, see the docstring; checked against the counts below


class Net(nn.Module):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.emb = nn.Embedding(V, D)
        n_in = D if kind.startswith("bag") else 2 * D
        self.body = (nn.Sequential(nn.Linear(n_in, H), nn.Tanh(), nn.Linear(H, V)) if kind.endswith("tanh")
                     else nn.Linear(n_in, V))

    def forward(self, x):
        e = self.emb(x)
        return self.body(e.sum(1) if self.kind.startswith("bag") else e.flatten(1))


def run(args):
    kind, seed = args
    torch.manual_seed(seed)
    net = Net(kind)
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    for _ in range(STEPS):
        opt.zero_grad()
        nn.functional.cross_entropy(net(X), Y).backward()
        opt.step()
    with torch.no_grad():
        logp = torch.log_softmax(net(X), -1)
        loss = float(-logp[torch.arange(len(Y)), Y].mean()) / LN2
        # probability of the correct third word after each of the four pairs
        third = [float(logp[i, Y[i]].exp()) for i, (a, b, c) in enumerate(PAIRS) if c in ("same", "diff")]
    return loss, third


if __name__ == "__main__":
    # exact entropy floor from counts
    from collections import Counter
    ctx, joint = Counter(), Counter()
    for a, b, c in PAIRS:
        ctx[(a, b)] += 1
        joint[(a, b, c)] += 1
    floor = -sum(n / len(PAIRS) * np.log2(n / ctx[(a, b)]) for (a, b, c), n in joint.items())
    assert abs(floor - FLOOR) < 1e-12 and len(PAIRS) == 16
    print(f"{len(WORLD)} sentences, {len(PAIRS)} predicted tokens; entropy floor {floor:.3f} bits/token; "
          f"a model that cannot represent xor: {0.75:.3f}")
    print(f"{'model':22s} {'loss (bits/token)':>28s} {'P(correct third word) per pair, mean':>40s}")
    out = {}
    for name, kind in [("ordered, linear", "ordered_linear"), ("ordered+tanh", "ordered_tanh"), ("bag of words+tanh", "bag_tanh")]:
        res = [run((kind, s)) for s in SEEDS]
        loss = np.array([r[0] for r in res])
        p3 = np.array([r[1] for r in res])
        m, lo, hi = bootstrap_interval(loss)
        out[kind] = (m, p3.mean(0))
        print(f"{name:22s} {m:10.4f} [{lo:.4f}, {hi:.4f}] {np.array2string(p3.mean(0), precision=3):>40s}  (seeds 0-4)")
    print("pairs in order: red red, red blue, blue red, blue blue")
    assert out["ordered_linear"][0] > 0.75 - 0.02            # linear: stuck at (or above) the xor floor 0.75, far above 0.5
    assert out["ordered_tanh"][0] < floor + 0.01             # tanh reaches the floor
    assert out["bag_tanh"][0] < floor + 0.01                 # symmetric rule: bag of words reaches it too
    assert np.all(np.abs(out["ordered_linear"][1] - 0.5) < 0.05) and np.all(out["ordered_tanh"][1] > 0.97)
