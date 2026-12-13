"""Counting Company: latent semantic analysis of the toy corpus, each sentence a document."""
import numpy as np

from utils import TOY_CORPUS, cosine

docs = [line.split() for line in TOY_CORPUS]
vocab = sorted({w for d in docs for w in d})
index = {w: i for i, w in enumerate(vocab)}
x = np.zeros((len(vocab), len(docs)))  # words by documents
for j, d in enumerate(docs):
    for w in d:
        x[index[w], j] += 1

PAIRS = [("dawn", "dusk"), ("king", "queen"), ("dawn", "king"), ("dawn", "xqzv"), ("breaks", "falls"), ("the", "dawn"), ("the", "xqzv")]
# Cosine of seven pairs for the raw rows and for the embeddings of the SVD with increasing d, in the order of PAIRS.
EXPECTED = {
    "counts": [0.00, 0.00, 0.00, 0.00, 0.00, 0.53, 0.25],
    1: [1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00],
    2: [1.00, 1.00, 0.95, -0.14, 1.00, 0.92, 0.27],
    3: [0.98, 1.00, -0.08, -0.01, 0.98, 0.64, 0.25],
    4: [0.23, 0.91, 0.00, 0.00, 0.23, 0.55, 0.25],
    5: [0.01, 0.82, -0.01, 0.00, 0.01, 0.53, 0.25],
    6: [0.00, 0.34, -0.04, 0.00, 0.00, 0.53, 0.25],
}

u, s, _ = np.linalg.svd(x, full_matrices=False)
print("rank of the matrix of counts:", int((s > 1e-9).sum()), " singular values:", np.round(s[:9], 2))
print(f"{'':8s}" + "".join(f"{a + '-' + b:>14s}" for a, b in PAIRS))
rows = {"counts": [cosine(x[index[a]], x[index[b]]) for a, b in PAIRS]}
for d in range(1, 7):
    e = u[:, :d] * s[:d]
    rows[d] = [cosine(e[index[a]], e[index[b]]) for a, b in PAIRS]
for name, row in rows.items():
    print(f"{str(name):8s}" + "".join(f"{v:14.2f}" for v in row))
    assert np.allclose(np.round(row, 2), EXPECTED[name], atol=0.011), (name, row)
assert int((s > 1e-9).sum()) == 9

# LSA does not see the order of the words: sorting the words of each sentence leaves the matrix, and so every cosine above, unchanged.
x_sorted = np.zeros_like(x)
for j, d in enumerate(docs):
    for w in sorted(d):
        x_sorted[index[w], j] += 1
assert np.array_equal(x, x_sorted)
# A window of one word does see it: the matrix of neighbours changes.
from utils import cooccurrence

_, c = cooccurrence(docs, window=1)
_, c_sorted = cooccurrence([sorted(d) for d in docs], window=1)
changed = int((c != c_sorted).sum())
print(f"sorting the words of every sentence: matrix of documents changed in 0 cells, matrix of windows in {changed} of {c.size} cells")
assert changed > 0
