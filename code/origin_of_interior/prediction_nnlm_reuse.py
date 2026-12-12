"""Learning by Predicting in Order, question 3: can the learned vectors be reused? A logistic regression predicts the class of a word (sky word or
court word) from its vector. It is trained on ten words and tested on two words it has never seen as an example: 'dusk' (sky) and 'queen' (court).
The vectors are the lookup table of the NNLM of question 1 trained on the whole toy corpus (d = 2, 5, 8; 5 seeds), compared with one-hot inputs
(which cannot transfer: the weight of an unseen word is never updated), with the PPMI-SVD vectors of the book and with the untrained
(random) lookup table, which shows what the classifier does when the vectors carry no information."""
import numpy as np
import torch

from prediction_nnlm_toy import INDEX, SENTENCES, V, examples, train
from utils import TOY_CORPUS, bootstrap_interval, cooccurrence, ppmi, truncated_svd

SKY = ["dawn", "dusk", "breaks", "falls", "hills", "sea"]
COURT = ["king", "queen", "wears", "rules", "crown", "land"]
HELD = {"dusk": 0, "queen": 1}  # word -> true class (0 sky, 1 court)
TRAIN_WORDS = [w for w in SKY + COURT if w not in HELD]
LABEL = {w: 0 for w in SKY} | {w: 1 for w in COURT}
SEEDS, STEPS, L2 = range(5), 500, 1e-2


def fit_predict(feat):
    """feat: dict word -> vector. Returns P(correct class) of dusk and queen after training on TRAIN_WORDS (Adam, L2 penalty)."""
    x = torch.tensor(np.array([feat[w] for w in TRAIN_WORDS]), dtype=torch.float32)
    y = torch.tensor([LABEL[w] for w in TRAIN_WORDS], dtype=torch.float32)
    w = torch.zeros(x.shape[1], requires_grad=True)
    b = torch.zeros(1, requires_grad=True)
    opt = torch.optim.Adam([w, b], lr=0.05)
    for _ in range(STEPS):
        opt.zero_grad()
        loss = torch.nn.functional.binary_cross_entropy_with_logits(x @ w + b, y) + L2 * (w ** 2).sum()
        loss.backward()
        opt.step()
    with torch.no_grad():
        return [float(torch.sigmoid((torch.tensor(feat[u], dtype=torch.float32) @ w + b) * (1 if c == 1 else -1))) for u, c in HELD.items()]


def table(net_or_matrix):
    e = net_or_matrix
    return {w: e[INDEX[w]] for w in SKY + COURT}


if __name__ == "__main__":
    torch.set_num_threads(1)
    full = examples(SENTENCES)
    rows = {}
    onehot = {w: np.eye(V)[INDEX[w]] for w in SKY + COURT}
    rows["one-hot"] = [fit_predict(onehot)]
    vocab, counts = cooccurrence([line.split() for line in TOY_CORPUS], window=1)
    ix = {w: i for i, w in enumerate(vocab)}
    for d in (2, 5):
        e = truncated_svd(ppmi(counts), d)
        rows[f"PPMI-SVD d={d}"] = [fit_predict({w: e[ix[w]] for w in SKY + COURT})]
    for d in (2, 5, 8):
        rows[f"NNLM d={d}"] = [fit_predict(table(train(full, "ordered_tanh", d, s).emb.weight.detach().numpy())) for s in SEEDS]
        rows[f"random d={d}"] = [fit_predict(table(np.random.default_rng(s).standard_normal((V, d)))) for s in SEEDS]
    print(f"train words: {TRAIN_WORDS}\nheld-out words: dusk (sky), queen (court); P(correct class), mean over seeds [95% bootstrap]")
    print(f"{'input':16s} {'dusk':>24s} {'queen':>24s} {'both right (fraction of seeds)':>32s}")
    summary = {}
    for name, r in rows.items():
        a = np.array(r)
        m, lo, hi = bootstrap_interval(a) if len(a) > 1 else (a[0], a[0], a[0])
        summary[name] = (m, (a > 0.5).all(1).mean())
        print(f"{name:16s} {m[0]:7.3f} [{lo[0]:.3f}, {hi[0]:.3f}] {m[1]:7.3f} [{lo[1]:.3f}, {hi[1]:.3f}] {summary[name][1]:>20.2f}")
    assert np.allclose(rows["one-hot"][0], 0.5, atol=1e-6)  # one-hot: an unseen word gets the bias only, and the classes are balanced
    assert summary["PPMI-SVD d=5"][1] == 1.0  # the book's d=5 vectors transfer to both held-out words (deterministic)
    # No assert for the NNLM rows: they do NOT transfer reliably (see tmp/origin_neural_results.md).
    print("note: the PPMI-SVD vectors of the book are one deterministic run (no seeds).")
