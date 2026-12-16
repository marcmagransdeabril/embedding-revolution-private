"""Learning by Predicting in Order, question 3: random text from the counts of a book and from an NNLM trained on it.

Pride and Prejudice as a stream of 128,565 words, as in `counting_markov_text.py`. Three models give the distribution of the next word.
Symmetric counts: P(c | w) from the matrix of neighbours before or after w, with a window of one word. Directed counts: P(c | w) from the words that follow w.
NNLM: the network of the section (shared table E, the vectors of the two previous words concatenated, one hidden layer with tanh, a softmax over the
vocabulary) trained with Adam on the triplets (w_{t-2}, w_{t-1}) -> w_t of the book, d = 30, 100 hidden units. Each model writes three phrases of 25 words that
start with `it is` (the counts only use the last one, `is`), and a long text of 2,000 words from which the script measures
the share of consecutive pairs that stand in that order in the book and the share of consecutive triples that occur in the book."""
import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "4"

import re
from collections import Counter

import numpy as np
import torch
from torch import nn

from counting_markov_text import count_neighbours
from utils import load_book, sample

torch.set_num_threads(4)
D, H, EPOCHS, BATCH, LR, SEED = 30, 100, 3, 256, 2e-3, 0  # three epochs: the held-out loss stops falling after the third
LN2 = float(np.log(2))
PHRASES, PHRASE_LEN, LONG_LEN = 3, 25, 2000


def train(words: list[str]):
    vocab = sorted(set(words))
    ix = {w: i for i, w in enumerate(vocab)}
    ids = torch.tensor([ix[w] for w in words])
    x = torch.stack([ids[:-2], ids[1:-1]], 1)
    y = ids[2:]
    split = int(0.9 * len(y))                                     # the last tenth of the book is held out
    torch.manual_seed(SEED)
    emb = nn.Embedding(len(vocab), D)
    body = nn.Sequential(nn.Linear(2 * D, H), nn.Tanh(), nn.Linear(H, len(vocab)))
    net = nn.ModuleDict({"emb": emb, "body": body})
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    f = lambda xb: body(emb(xb).flatten(1))
    for epoch in range(EPOCHS):
        perm = torch.randperm(split)
        for i in range(0, split, BATCH):
            b = perm[i:i + BATCH]
            loss = nn.functional.cross_entropy(f(x[b]), y[b])
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            tr = nn.functional.cross_entropy(f(x[:split]), y[:split]).item() / LN2
            ho = nn.functional.cross_entropy(f(x[split:]), y[split:]).item() / LN2
        print(f"epoch {epoch + 1}: train {tr:.2f} bits, held out {ho:.2f} bits per word")
    return vocab, ix, f


def nnlm_text(vocab, ix, f, prefix, length, rng):
    out = list(prefix)
    while len(out) < length:
        with torch.no_grad():
            p = torch.softmax(f(torch.tensor([[ix[out[-2]], ix[out[-1]]]])), -1)[0].numpy().astype("float64")
        out.append(vocab[rng.choice(len(vocab), p=p / p.sum())])
    return out


def chain_text(counts, prefix, length, rng):
    out = list(prefix)
    while len(out) < length:
        out += sample(counts[out[-1]], 1, rng) if counts[out[-1]] else [prefix[-1]]
    return out


def main():
    words = re.findall(r"[a-z']+", load_book())
    prefix = ["it", "is"]                                          # the first two words of the story
    pairs, triples = set(zip(words, words[1:])), set(zip(words, words[1:], words[2:]))
    vocab, ix, f = train(words)
    sym, directed = count_neighbours(words, True), count_neighbours(words, False)
    models = {
        "symmetric counts": lambda n, r: chain_text(sym, prefix, n, r),
        "directed counts": lambda n, r: chain_text(directed, prefix, n, r),
        "NNLM": lambda n, r: nnlm_text(vocab, ix, f, prefix, n, r),
    }
    stats = {}
    for name, gen in models.items():
        print(f"\n{name}")
        for k in range(PHRASES):
            print("   ", " ".join(gen(PHRASE_LEN, np.random.default_rng(100 + k))))
        text = gen(LONG_LEN, np.random.default_rng(1))
        in_order = np.mean([p in pairs for p in zip(text, text[1:])])
        known = np.mean([t in triples for t in zip(text, text[1:], text[2:])])
        stats[name] = (in_order, known)
        print(f"  over {LONG_LEN} words: {in_order:.1%} of the pairs and {known:.1%} of the triples occur in the book, in this order")
    assert stats["directed counts"][0] == 1.0 and stats["symmetric counts"][0] < 0.8


if __name__ == "__main__":
    main()
