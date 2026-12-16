"""Learning by Predicting in Order, question 1: a count table of next-word probabilities versus the neural language model of
Bengio et al. (2003) on the toy corpus, with the ablations (no hidden layer, no word order), the cosines of the learned lookup table
and text generated from the model.

Setup. Each sentence of utils.TOY_CORPUS gets two start tokens <s> <s> in front and one end token </s> behind, so that every word,
including the first, is predicted from the two previous tokens (n = 3). The training examples are the (context, next word) pairs of
all the 13 sentences, duplicates included (so the empirical distribution is the one of the corpus).
Held-out design: leave one *distinct* sentence out (11 distinct sentences; the two repeated ones are removed with all their copies),
train on the rest, and measure the surprisal in bits of the tokens of the held-out sentence; the numbers pool all the held-out tokens."""
import os
from concurrent.futures import ProcessPoolExecutor

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

from collections import Counter, defaultdict

import numpy as np
import torch
from torch import nn

from utils import TOY_CORPUS, bootstrap_interval, cooccurrence, cosine, ppmi, truncated_svd

torch.set_num_threads(1)
LN2 = float(np.log(2))
SEEDS, DIMS, HIDDEN, STEPS, LR = range(5), [2, 4, 5, 8, 12], 8, 1000, 0.05
PAIRS = [("dawn", "dusk"), ("king", "queen"), ("dawn", "king"), ("dawn", "xqzv"), ("breaks", "falls"), ("the", "dawn"), ("the", "xqzv")]
KINDS = {"ordered+tanh (NNLM)": "ordered_tanh", "ordered, linear": "ordered_linear", "bag of words+tanh": "bag_tanh"}
SENTENCES = [["<s>", "<s>"] + line.split() + ["</s>"] for line in TOY_CORPUS]
DISTINCT = list(dict.fromkeys(tuple(s) for s in SENTENCES))
VOCAB = sorted({w for s in SENTENCES for w in s})  # inputs: 17 symbols including <s>; outputs: all but <s>
INDEX = {w: i for i, w in enumerate(VOCAB)}
V = len(VOCAB)
N_OUT = V - 1  # <s> is never predicted; it stays in the output layer with probability pushed to ~0 (counted in the parameters)


def examples(sentences):
    """Counter of ((w1, w2), w3) over the sentences."""
    c = Counter()
    for s in sentences:
        for i in range(2, len(s)):
            c[((s[i - 2], s[i - 1]), s[i])] += 1
    return c


def to_tensors(c):
    keys = list(c)
    x = torch.tensor([[INDEX[a], INDEX[b]] for (a, b), _ in keys])
    y = torch.tensor([INDEX[w] for _, w in keys])
    w = torch.tensor([c[k] for k in keys], dtype=torch.float32)
    return x, y, w / w.sum()


def entropy_floor(c):
    """Exact conditional entropy H(next | two previous tokens) in bits per token, from the counts c."""
    ctx = Counter()
    for (cx, _), n in c.items():
        ctx[cx] += n
    total = sum(c.values())
    return -sum(n / total * np.log2(n / ctx[cx]) for (cx, _), n in c.items())


class Net(nn.Module):
    def __init__(self, kind, d, h=HIDDEN):
        super().__init__()
        self.kind = kind
        self.emb = nn.Embedding(V, d)
        n_in = d if kind.startswith("bag") else 2 * d
        if kind.endswith("tanh"):
            self.body = nn.Sequential(nn.Linear(n_in, h), nn.Tanh(), nn.Linear(h, V))
        else:
            self.body = nn.Linear(n_in, V)

    def forward(self, x):
        e = self.emb(x)  # (batch, 2, d)
        z = e.sum(1) if self.kind.startswith("bag") else e.flatten(1)
        return self.body(z)  # logits over V symbols


def n_params(kind, d, h=HIDDEN):
    return sum(p.numel() for p in Net(kind, d, h).parameters())


def train(c, kind, d, seed, steps=STEPS):
    """Full-batch Adam on the cross-entropy (nats) of the weighted examples c."""
    torch.manual_seed(seed)
    net = Net(kind, d)
    x, y, w = to_tensors(c)
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    for _ in range(steps):
        opt.zero_grad()
        loss = (nn.functional.cross_entropy(net(x), y, reduction="none") * w).sum()
        loss.backward()
        opt.step()
    return net


@torch.no_grad()
def surprisal_bits(net, sentence_examples):
    """List of surprisals (bits) of each ((w1, w2), w3) in the list."""
    x = torch.tensor([[INDEX[a], INDEX[b]] for (a, b), _ in sentence_examples])
    y = torch.tensor([INDEX[w] for _, w in sentence_examples])
    return (nn.functional.cross_entropy(net(x), y, reduction="none") / LN2).numpy()


def table_surprisal(train_c, test_list, k):
    """Add-k table over the N_OUT output symbols; k = 0 is the maximum likelihood table (inf for unseen events)."""
    ctx = Counter()
    for (cx, _), n in train_c.items():
        ctx[cx] += n
    out = []
    for cx, w in test_list:
        num, den = train_c.get((cx, w), 0) + k, ctx[cx] + k * N_OUT
        out.append(np.inf if num == 0 else -np.log2(num / den))
    return np.array(out)


def fold(args):
    """Train on all distinct sentences but one; surprisals of the held-out sentence for every model."""
    kind, d, seed, held = args
    train_c = examples([s for s in SENTENCES if tuple(s) != DISTINCT[held]])
    test = list(examples([list(DISTINCT[held])]).elements())
    net = train(train_c, kind, d, seed)
    return surprisal_bits(net, test), train_c, test


def fold_light(args):
    return fold(args)[0]


def cos_table(net):
    e = net.emb.weight.detach().numpy()
    return [cosine(e[INDEX[a]], e[INDEX[b]]) for a, b in PAIRS]


def full_fit(args):
    kind, d, seed = args
    c = examples(SENTENCES)
    net = train(c, kind, d, seed)
    x, y, w = to_tensors(c)
    with torch.no_grad():
        ce = float((nn.functional.cross_entropy(net(x), y, reduction="none") * w).sum()) / LN2
    return ce, cos_table(net), net.emb.weight.detach().numpy()


def ci(x):
    m, lo, hi = bootstrap_interval(np.asarray(x))
    return m, lo, hi


def generate(net, rng, n_sent):
    """Sample sentences from the model, starting from <s> <s>, until </s> (at most 12 words)."""
    out = []
    for _ in range(n_sent):
        ctx, words = ["<s>", "<s>"], []
        for _ in range(12):
            with torch.no_grad():
                p = torch.softmax(net(torch.tensor([[INDEX[ctx[-2]], INDEX[ctx[-1]]]])), -1)[0].numpy()
            p[INDEX["<s>"]] = 0
            w = VOCAB[rng.choice(V, p=p / p.sum())]
            if w == "</s>":
                break
            words.append(w)
            ctx.append(w)
        out.append(words)
    return out


def ordered_bigram_fraction(sents, corpus_bigrams):
    pairs = [(a, b) for s in sents for a, b in zip(["<s>"] + s, s + ["</s>"])]
    return float(np.mean([p in corpus_bigrams for p in pairs]))


if __name__ == "__main__":
    full = examples(SENTENCES)
    floor = entropy_floor(full)
    n_tok = sum(full.values())
    contexts = {cx for cx, _ in full}
    print(f"{len(SENTENCES)} sentences ({len(DISTINCT)} distinct), {n_tok} predicted tokens, vocabulary of {V} symbols "
          f"(<s> only as input), {len(full)} distinct (context, word) pairs\n")

    # (a) parameters
    table_params = len(contexts) * N_OUT
    print("== (a) parameters ==")
    print(f"count table n=3: {len(contexts)} observed contexts x {N_OUT} outputs = {table_params} cells "
          f"(all {V}^2 = {V ** 2} possible contexts: {V ** 2 * N_OUT} cells)")
    for d in DIMS:
        print(f"NNLM d={d}, h={HIDDEN}: {n_params('ordered_tanh', d)} parameters")
    assert V == 18 and N_OUT == 17 and table_params == 26 * 17 == 442
    assert n_params("ordered_tanh", 5) == 18 * 5 + (10 * 8 + 8) + (8 * 18 + 18)
    print(f"entropy floor H(next | 2 previous tokens) = {floor:.4f} bits/token\n")

    with ProcessPoolExecutor(12) as pool:
        # (a, c) leave-one-sentence-out
        jobs = [(kind, d, seed, h) for kind in KINDS.values() for d in ([2, 5, 12] if kind == "ordered_tanh" else [5])
                for seed in SEEDS for h in range(len(DISTINCT))]
        res = dict(zip(jobs, pool.map(fold_light, jobs)))
        print("== (a) held-out surprisal, leave-one-distinct-sentence-out, bits per token ==")
        tests = {h: list(examples([list(DISTINCT[h])]).elements()) for h in range(len(DISTINCT))}
        pooled_n = sum(len(t) for t in tests.values())
        for k in [0, 1, 0.1, 0.01, 0.001]:
            s = np.concatenate([table_surprisal(examples([s for s in SENTENCES if tuple(s) != DISTINCT[h]]), tests[h], k)
                                for h in range(len(DISTINCT))])
            zero = np.isinf(s).mean()
            print(f"table n=3 add-{k}: mean {s.mean():.3f}   (fraction of held-out tokens with probability 0: {zero:.3f})")
            if k == 0:
                zero_frac = zero
            if k == 1:
                table_k1 = s.mean()
            if k == 0.1:
                table_k01 = s.mean()
            if k == 0.001:
                table_k0001 = s.mean()
        # the model of every held-out token (pooled over sentences), per seed
        def pooled(kind, d):
            return np.array([np.concatenate([res[(kind, d, seed, h)] for h in range(len(DISTINCT))]).mean() for seed in SEEDS])
        nn_by_d = {}
        for d in (2, 5, 12):
            m, lo, hi = ci(pooled("ordered_tanh", d))
            nn_by_d[d] = m
            print(f"NNLM d={d:2d}: {m:.3f} [{lo:.3f}, {hi:.3f}]  (5 seeds, bootstrap 95%)")
        # the sentence asked for in the brief
        h0 = DISTINCT.index(tuple("<s> <s> the dusk falls over the sea </s>".split()))
        sea = np.array([res[("ordered_tanh", 5, seed, h0)] for seed in SEEDS]).mean(0)
        tr = examples([s for s in SENTENCES if tuple(s) != DISTINCT[h0]])
        print("\nheld-out 'the dusk falls over the sea' (NNLM d=5, mean of 5 seeds; table add-0.1; table MLE), bits per token:")
        for (cx, w), a, b, c0 in zip(tests[h0], sea, table_surprisal(tr, tests[h0], 0.1), table_surprisal(tr, tests[h0], 0)):
            print(f"  {' '.join(cx)} -> {w:5s} NNLM {a:6.2f}   add-0.1 {b:6.2f}   MLE {abs(c0):6.2f}")
        # the tokens the MLE table cannot score: how do the smoothed table and the models score them?
        mask = np.concatenate([np.isinf(table_surprisal(examples([s for s in SENTENCES if tuple(s) != DISTINCT[h]]), tests[h], 0))
                               for h in range(len(DISTINCT))])
        print(f"\non the {mask.sum()} of {mask.size} held-out tokens that the MLE table scores with probability 0 (bits per token):")
        for name, kind, d in [("NNLM d=5", "ordered_tanh", 5), ("linear d=5", "ordered_linear", 5), ("bag d=5", "bag_tanh", 5)]:
            v = np.mean([np.concatenate([res[(kind, d, seed, h)] for h in range(len(DISTINCT))])[mask].mean() for seed in SEEDS])
            print(f"  {name}: {v:.3f}")
        for k in (1, 0.1, 0.01):
            sk = np.concatenate([table_surprisal(examples([s for s in SENTENCES if tuple(s) != DISTINCT[h]]), tests[h], k)
                                 for h in range(len(DISTINCT))])
            print(f"  table add-{k}: {sk[mask].mean():.3f}  (on the other tokens: {sk[~mask].mean():.3f})")
        for name, kind, d in [("NNLM d=5", "ordered_tanh", 5)]:
            v = np.mean([np.concatenate([res[(kind, d, seed, h)] for h in range(len(DISTINCT))])[~mask].mean() for seed in SEEDS])
            print(f"  {name} on the other tokens: {v:.3f}")
        print("\nmost surprising held-out tokens for the MLE table (infinite):")
        for h in range(len(DISTINCT)):
            tr = examples([s for s in SENTENCES if tuple(s) != DISTINCT[h]])
            for (cx, w), v in zip(tests[h], table_surprisal(tr, tests[h], 0)):
                if np.isinf(v):
                    print(f"  held out '{' '.join(DISTINCT[h][2:-1])}': {' '.join(cx)} -> {w}")

        # (c) ablations
        print("\n== (c) ablations, d=5, h=8, mean over 5 seeds [95% bootstrap] ==")
        fits = {kind: list(pool.map(full_fit, [(kind, 5, seed) for seed in SEEDS])) for kind in KINDS.values()}
        abl = {}
        for name, kind in KINDS.items():
            ho = ci(pooled(kind, 5))
            tr_ = ci([f[0] for f in fits[kind]])
            abl[kind] = (ho[0], tr_[0])
            print(f"{name:22s} params {n_params(kind, 5):4d}  held-out {ho[0]:.3f} [{ho[1]:.3f}, {ho[2]:.3f}]  "
                  f"train CE {tr_[0]:.4f} [{tr_[1]:.4f}, {tr_[2]:.4f}]  (floor {floor:.4f})")

        # (b) cosines at several d, trained on the whole corpus
        print("\n== (b) cosines of the learned lookup table (trained on all 13 sentences) ==")
        sweep = {d: list(pool.map(full_fit, [("ordered_tanh", d, seed) for seed in SEEDS])) for d in DIMS}
    print(f"{'':8s}" + "".join(f"{a + '-' + b:>26s}" for a, b in PAIRS) + "   train CE")
    cos_summary = {}
    for d in DIMS:
        a = np.array([f[1] for f in sweep[d]])
        m, lo, hi = ci(a)
        cos_summary[d] = m
        print(f"NNLM d={d:2d} " + "".join(f"{m[j]:8.3f} [{lo[j]:6.3f},{hi[j]:6.3f}]" for j in range(len(PAIRS)))
              + f"   {np.mean([f[0] for f in sweep[d]]):.4f}")
    vocab, counts = cooccurrence([line.split() for line in TOY_CORPUS], window=1)
    ix = {w: i for i, w in enumerate(vocab)}
    pm = ppmi(counts)
    print("reference PPMI-SVD (book): " + "; ".join(
        f"d={d}: " + " ".join(f"{cosine(truncated_svd(pm, d)[ix[a]], truncated_svd(pm, d)[ix[b]]):.3f}" for a, b in PAIRS) for d in (4, 5, 12)))
    print("norms of the vectors of xqzv, jwk (d=5, seed 0):",
          [round(float(np.linalg.norm(sweep[5][0][2][INDEX[w]])), 3) for w in ("xqzv", "jwk")],
          " (they are only updated through a few contexts; with a random start the cosines are mostly the initial ones)")
    print("per-seed dawn-dusk cosine at d=5:", [round(f[1][0], 3) for f in sweep[5]])

    # generation
    print("\n== generation from the NNLM (d=5, 5 seeds x 200 sentences) vs the symmetric window chain ==")
    corpus_bigrams = {p for s in SENTENCES for p in zip(s[1:-1], s[2:])} | {("<s>", "the")}
    corpus_set = {tuple(s[2:-1]) for s in SENTENCES}
    rng = np.random.default_rng(0)
    gen = []
    for seed in SEEDS:
        net = train(full, "ordered_tanh", 5, seed)
        gen += generate(net, rng, 200)
    frac_nn = ordered_bigram_fraction(gen, corpus_bigrams)
    start_the = np.mean([s[:1] == ["the"] for s in gen])
    in_corpus = np.mean([tuple(s) in corpus_set for s in gen])
    # symmetric chain: next word ~ row of C (window 1), no order, no end token; 6 words per walk, compared in the same way
    chain = []
    for _ in range(1000):
        i, s = ix["the"], ["the"]
        for _ in range(5):
            i = rng.choice(len(vocab), p=counts[i] / counts[i].sum())
            s.append(vocab[i])
        chain.append(s)
    pairs_c = [p for s in chain for p in zip(s[:-1], s[1:])]
    frac_chain = float(np.mean([p in corpus_bigrams for p in pairs_c]))
    print(f"NNLM: {start_the:.3f} of sentences start with 'the'; {frac_nn:.3f} of bigrams (incl. <s>the and the end) occur in this order "
          f"in the corpus; {in_corpus:.3f} of sentences are corpus sentences")
    print(f"symmetric chain from 'the', 5 steps: {frac_chain:.3f} of bigrams occur in this order in the corpus")
    print("examples:", [" ".join(s) for s in gen[:6]])
    nov = [" ".join(s) for s in gen if tuple(s) not in corpus_set][:6]
    print("novel sentences:", nov)

    # asserts for the load-bearing claims
    assert zero_frac > 0.1, zero_frac                     # the MLE table gives probability 0 to >10% of the held-out tokens
    assert np.isfinite(nn_by_d[5]) and np.isfinite(table_k1)  # NNLM and smoothed tables score every held-out token
    print(f"\nsummary: MLE zero-probability {zero_frac:.3f}; add-1 {table_k1:.3f}; add-0.1 {table_k01:.3f}; add-0.001 {table_k0001:.3f}; NNLM d=5 {nn_by_d[5]:.3f}")
    assert all(f[0] >= floor - 1e-3 for k in fits.values() for f in k)  # training CE cannot go below the entropy floor
    assert abs(abl["ordered_tanh"][1] - floor) < 0.05    # NNLM reaches the floor on the training set
    assert frac_nn > 0.95 and frac_chain < frac_nn - 0.2  # ordered generation respects the order, the symmetric chain does not
