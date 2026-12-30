"""From Counting to Geometry, question 1: truncated SVD of the PPMI matrix of the toy corpus (tbl-svd and the coordinates along the patterns)."""
import numpy as np

from utils import TOY_CORPUS, cooccurrence, cosine, ppmi, truncated_svd

vocab, counts = cooccurrence([line.split() for line in TOY_CORPUS], window=1)
index = {w: i for i, w in enumerate(vocab)}
pmi = ppmi(counts)

PAIRS = [("dawn", "dusk"), ("king", "queen"), ("dawn", "king"), ("dawn", "xqzv"), ("breaks", "falls"), ("the", "dawn"), ("the", "xqzv")]
DIMS = [1, 2, 4, 8, 16]
# Rows of tbl-svd (PPMI, then SVD with each d), in the order of PAIRS.
TBL_SVD = {
    "PPMI": [0.031, 0.976, 0.040, 0.000, 0.302, 0.000, 0.000],
    1: [1.000, 1.000, 1.000, 0.000, 1.000, 1.000, 0.000],
    2: [1.000, 1.000, 0.963, 0.000, 1.000, 0.186, 0.000],
    4: [0.995, 1.000, -0.048, 0.000, 0.997, -0.086, 0.000],
    8: [-0.013, 1.000, -0.077, 0.000, 0.280, 0.014, 0.000],
    16: [0.031, 0.976, 0.040, 0.000, 0.302, 0.000, 0.000],
}

# tbl-svd: cosine of seven pairs for the PPMI matrix and for the embeddings with increasing d.
print(f"{'':10s}" + "".join(f"{a + '-' + b:>14s}" for a, b in PAIRS))
rows = {"PPMI": [cosine(pmi[index[a]], pmi[index[b]]) for a, b in PAIRS]}
for d in DIMS:
    e = truncated_svd(pmi, d)
    # For d <= 4 the vector of `xqzv` is zero (up to rounding errors of 1e-16): the cosine is undefined, and we store 0 here and the table shows a dash.
    rows[d] = [0.0 if min(np.linalg.norm(e[index[a]]), np.linalg.norm(e[index[b]])) < 1e-8
               else cosine(e[index[a]], e[index[b]]) for a, b in PAIRS]
for name, row in rows.items():
    print(f"{str(name):10s}" + "".join(f"{c:14.3f}" for c in row))
    assert np.allclose(row, TBL_SVD[name], atol=0.00051), (name, row)

# `breaks` and `falls` share only the neighbour `over`: similar in the embeddings, not in the PPMI matrix.
assert rows["PPMI"][4] < 0.4 and rows[4][4] > 0.99

# Coordinates of fourteen words along the first seven patterns (columns of U Sigma), and singular values.
u, s, _ = np.linalg.svd(pmi)
coords = u * s
WORDS = ["dawn", "dusk", "breaks", "falls", "over", "king", "queen", "sovereign", "wears", "rules", "reigns", "the", "xqzv", "jwk"]
print("\nword      " + "".join(f"{k:>7d}" for k in range(1, 8)))
for w in WORDS:
    print(f"{w:10s}" + "".join(f"{c:7.2f}" for c in coords[index[w], :7]))
print(f"{'sigma':10s}" + "".join(f"{x:7.2f}" for x in s[:7]))
print("sigma_8..14:", np.round(s[7:14], 2))

assert np.allclose(s[:14], [6.41, 6.06, 5.19, 5.18, 4.76, 3.78, 3.78, 3.44, 3.38, 3.05, 2.69, 2.63, 0.52, 0.52], atol=0.005)
assert int((s > 1e-9).sum()) == 14
# The sign of a whole column is arbitrary, so compare absolute values, and check the relative signs inside a column.
assert abs(coords[index["dawn"], 1] - 1.14) < 0.005 and abs(coords[index["falls"], 1] + 2.18) < 0.005
for k in (5, 6):  # dawn and dusk lean in opposite ways on the sixth and seventh patterns, as do breaks and falls
    assert coords[index["dawn"], k] * coords[index["dusk"], k] < 0
    assert coords[index["breaks"], k] * coords[index["falls"], k] < 0
assert np.allclose(coords[index["xqzv"], :4], 0, atol=1e-8) and abs(abs(coords[index["xqzv"], 4]) - 2.86) < 0.005

# `the` (up to the sign of each column): small on the sky/court patterns.
assert np.allclose(np.abs(coords[index["the"], :7]), [2.02, 1.16, 0.53, 0.61, 0, 0.29, 0.35], atol=0.005)

# Why d is a dial: too few dimensions merge unrelated words (dawn with king), too many keep every distinction (dawn from dusk).
assert rows[2][2] > 0.5 > rows[4][2] + 0.4 and rows[4][0] > 0.99 and rows[8][0] < 0.1
