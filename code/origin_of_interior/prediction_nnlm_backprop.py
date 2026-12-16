"""Learning by Predicting in Order, question 1: the gradient of the loss of one triplet with respect to every parameter of the NNLM, by backpropagation.

The network is the one of the section: a table E (18 x 5), the concatenation of the rows of the two context words, a hidden layer of 8 tanh units
(W1 8 x 10, b1) and a softmax over the 18 symbols (W2 18 x 8, b2), 340 numbers in all. The triplet is (the, king) -> rules. The loss is the surprisal
in bits, l = -log2 p[rules]. The script runs the forward pass, the backward pass one layer at a time (each line is one rule of the chain rule), and
checks every one of the 340 gradients against a central finite difference. It asserts the properties that the answer states: the gradient of the
scores sums to zero, only two rows of E receive a gradient, and 260 of the 340 parameters have a non-zero gradient."""
import numpy as np

from utils import TOY_CORPUS

LN2 = float(np.log(2))
D, H = 5, 8
SENTENCES = [["<s>", "<s>"] + line.split() + ["</s>"] for line in TOY_CORPUS]
VOCAB = sorted({w for s in SENTENCES for w in s})
INDEX = {w: i for i, w in enumerate(VOCAB)}
V = len(VOCAB)

rng = np.random.default_rng(0)
P = {"E": rng.normal(0, 0.3, (V, D)),
     "W1": rng.normal(0, 0.3, (H, 2 * D)), "b1": np.zeros(H),
     "W2": rng.normal(0, 0.3, (V, H)), "b2": np.zeros(V)}
CONTEXT, TARGET = ("the", "king"), "rules"
ctx = [INDEX[w] for w in CONTEXT]
y = INDEX[TARGET]


def forward(p):
    e = [p["E"][i] for i in ctx]                    # rows of E (lookup of the one-hot vectors)
    x = np.concatenate(e)                           # x, 2d = 10 numbers
    h = np.tanh(p["W1"] @ x + p["b1"])              # hidden layer, H = 8 numbers
    z = p["W2"] @ h + p["b2"]                       # scores, one per symbol
    q = np.exp(z - z.max())
    q /= q.sum()                                    # softmax
    return x, h, q, -np.log2(q[y])                  # loss in bits


def backward(p):
    x, h, q, loss = forward(p)
    dz = (q - np.eye(V)[y]) / LN2                   # d loss / d scores: softmax with cross-entropy, in bits
    g = {"W2": np.outer(dz, h), "b2": dz}           # scores = W2 h + b2
    dh = p["W2"].T @ dz                             # back through W2
    da = dh * (1 - h ** 2)                          # back through tanh: tanh' = 1 - tanh^2
    g["W1"], g["b1"] = np.outer(da, x), da          # pre-activation = W1 x + b1
    dx = p["W1"].T @ da                             # back through W1
    g["E"] = np.zeros_like(p["E"])
    for k, i in enumerate(ctx):                     # x is a concatenation: dx splits in two; rows add up if a word is repeated
        g["E"][i] += dx[k * D:(k + 1) * D]
    return g, dz, loss


def numeric(p, name, eps=1e-6):
    out = np.zeros_like(p[name])
    for ix in np.ndindex(*p[name].shape):
        old = p[name][ix]
        p[name][ix] = old + eps
        up = forward(p)[3]
        p[name][ix] = old - eps
        down = forward(p)[3]
        p[name][ix] = old
        out[ix] = (up - down) / (2 * eps)
    return out


if __name__ == "__main__":
    g, dz, loss = backward(P)
    x, h, q, _ = forward(P)
    print(f"vocabulary {V} symbols, parameters {sum(a.size for a in P.values())}")
    print(f"forward: loss {loss:.3f} bits (uniform guess {np.log2(V):.3f}), p[{TARGET}] = {q[y]:.4f}")
    print(f"dz: at {TARGET} {dz[y]:.3f}, at the other symbols {np.min(np.delete(dz, y)):.3f} to {np.max(np.delete(dz, y)):.3f}, sum {dz.sum():.1e}")
    worst = 0.0
    nonzero = 0
    for name in ("E", "W1", "b1", "W2", "b2"):
        err = np.abs(g[name] - numeric(P, name)).max()
        worst = max(worst, err)
        nz = int((g[name] != 0).sum())
        nonzero += nz
        print(f"{name:3s} shape {str(g[name].shape):8s} non-zero {nz:3d}/{g[name].size:3d}  norm {np.linalg.norm(g[name]):.4f}  max |backprop - numeric| {err:.1e}")
    rows = [VOCAB[i] for i in range(V) if np.any(g["E"][i] != 0)]
    print(f"rows of E with a gradient: {rows}; parameters with a gradient: {nonzero}/340")
    assert abs(dz.sum()) < 1e-12 and worst < 1e-7 and rows == sorted(CONTEXT) and nonzero == 260
    # one step of gradient descent lowers the loss of the triplet
    step = {k: P[k] - 0.5 * g[k] for k in P}
    print(f"after one step with learning rate 0.5: loss {forward(step)[3]:.3f} bits")
    assert forward(step)[3] < loss
