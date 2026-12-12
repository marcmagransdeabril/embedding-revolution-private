"""Borrowing the Company, question 4: how close are the neighbours of a distilled static table to those of the spaces counted on the toy text, and what happens to words the toy text has never seen?

Compares PPMI-SVD (window 1, d=5) of utils.TOY_CORPUS with (i) minishlab/potion-base-8M (Tokenlearn-trained, released) and (ii) a pure distillation of all-MiniLM-L6-v2 made here."""
import os
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from distilled_common import *
from distilled_common import _fetch
from utils import TOY_CORPUS, cooccurrence, cosine, ppmi, truncated_svd

np.random.seed(0)
WORDS = "dawn dusk breaks falls over hills sea king queen wears rules crown land".split()
vocab, counts = cooccurrence([l.split() for l in TOY_CORPUS], window=1)
ix = {w: i for i, w in enumerate(vocab)}
E5 = truncated_svd(ppmi(counts), 5)
models = {"potion-base-8M": load_potion(), "M2V-MiniLM-L6": load_distilled()}


def identity(name, m):
    d = Path(_fetch(POTION, POTION_REV)) if name.startswith("potion") else M2V_DIR
    return dict(name=name, vocab=len(m.embedding), dim=m.dim, MB=round(os.path.getsize(os.path.realpath(d / "model.safetensors")) / 1e6, 1),
                base=m.base_model_name, dtype=str(m.embedding.dtype))


print("(a) identity"); [print(identity(n, m)) for n, m in models.items()]
print("config potion:", json.dumps(models["potion-base-8M"].config))
print("config M2V   :", json.dumps(models["M2V-MiniLM-L6"].config))

PAIRS = [("dawn", "dusk"), ("king", "queen"), ("dawn", "king"), ("breaks", "falls")]
print("\n(b) cosines of the four pairs")
print(f"{'':16s}" + "".join(f"{a}-{b:>8s}"[:14].rjust(14) for a, b in PAIRS))
print(f"{'PPMI-SVD d=5':16s}" + "".join(f"{cosine(E5[ix[a]], E5[ix[b]]):14.3f}" for a, b in PAIRS))
V = {}
for n, m in models.items():
    V[n] = word_vectors(m, WORDS)
    w = {x: V[n][i] for i, x in enumerate(WORDS)}
    print(f"{n:16s}" + "".join(f"{cos(w[a], w[b]):14.3f}" for a, b in PAIRS))


def cosmat(X):
    X = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
    return X @ X.T


Cs = {"PPMI-SVD d=5": cosmat(E5[[ix[w] for w in WORDS]]), **{n: cosmat(v) for n, v in V.items()}}
off = ~np.eye(13, dtype=bool)


def row_rho(A, B):
    return np.mean([spearmanr(A[i][off[i]], B[i][off[i]])[0] for i in range(13)])


print("\nmean Spearman of rows (13x13 cosine matrices, diagonal excluded)")
names = list(Cs)
for a in names:
    print(f"{a:16s}" + "".join(f"{row_rho(Cs[a], Cs[b]):9.3f}" for b in names))
# Chance level: rows of one space against randomly permuted words of another
rng = np.random.default_rng(0)
null = []
for _ in range(200):
    p = rng.permutation(13)
    B = Cs["potion-base-8M"][np.ix_(p, p)]
    null.append(row_rho(Cs["PPMI-SVD d=5"], B))
print(f"null (shuffled word labels, 200 draws): mean {np.mean(null):.3f}, 95th pct {np.percentile(null, 95):.3f}, max {np.max(null):.3f}")

print("\ntop-3 neighbours among the 13 toy words")
top = {}
for n, C in Cs.items():
    top[n] = {}
    for i, w in enumerate(WORDS):
        s = np.where(off[i], C[i], -9)
        top[n][w] = [WORDS[j] for j in np.argsort(-s)[:3]]
for w in WORDS:
    print(f"{w:7s}" + "".join(f" | {n[:8]}: {' '.join(top[n][w]):22s}" for n in Cs))
for n in ("potion-base-8M", "M2V-MiniLM-L6"):
    ov = np.mean([len(set(top[n][w][:3]) & set(top["PPMI-SVD d=5"][w])) / 3 for w in WORDS])
    print(f"top-3 overlap PPMI vs {n}: {ov:.2f}   top-1 agreement: {np.mean([top[n][w][0] == top['PPMI-SVD d=5'][w][0] for w in WORDS]):.2f}")

print("\nnearest neighbours in the whole vocabulary")
for n, m in models.items():
    toks = m.tokenizer.get_vocab() if hasattr(m.tokenizer, "get_vocab") else None
    inv = {i: t for t, i in toks.items()}
    E = m.embedding.astype(float)
    En = E / np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-12)
    for w in ("dawn", "king"):
        q = word_vectors(m, [w])[0]; q /= np.linalg.norm(q)
        s = En @ q
        print(f"{n:16s} {w:5s}:", " ".join(inv[j] for j in np.argsort(-s)[:11] if inv[j] != w)[:120])

print("\n(c) words outside the toy corpus")
for n, m in models.items():
    print(n)
    for w in ("xqzv", "jwk", "dawn", "puppy"):
        print(f"  {w:6s} pieces:", m.tokenizer.encode(w, add_special_tokens=False).tokens)
    x, j, d = word_vectors(m, ["xqzv", "jwk", "dawn"])
    print(f"  norm of raw rows: xqzv {np.linalg.norm(m.encode(['xqzv'], normalize=False)):.3f} jwk {np.linalg.norm(m.encode(['jwk'], normalize=False)):.3f}"
          f"; cos(xqzv,jwk)={cos(x, j):.3f}  cos(xqzv,dawn)={cos(x, d):.3f}  cos(jwk,dawn)={cos(j, d):.3f}")
    # How typical are these cosines? Mean cosine of xqzv with the 13 toy words
    print(f"  mean cos(xqzv, 13 toy words)={np.mean([cos(x, v) for v in V[n]]):.3f}; mean cos between toy words={Cs[n][off].mean():.3f}")
    animals = "cat dog bird animal puppy".split()
    A = word_vectors(m, animals)
    toy_animals = ["cat", "dog", "bird", "animal"]
    s = {a: cos(A[4], A[i]) for i, a in enumerate(animals[:4])}
    print("  puppy vs", {k: round(v, 3) for k, v in s.items()})
    assert max(s, key=s.get) == "dog", n
    # restricted to the toy vocabulary (the 15 toy words + animals): nearest toy word of puppy
    toyv = [w for w in vocab if w != "the"] + toy_animals
    T = word_vectors(m, toyv); p = A[4]
    r = sorted(((cos(p, T[i]), toyv[i]) for i in range(len(toyv))), reverse=True)[:3]
    Tt = word_vectors(m, [w for w in vocab if w != "the"])
    print("  puppy nearest among the actual toy words:", sorted(((round(cos(p, Tt[i]), 3), w) for i, w in enumerate([w for w in vocab if w != "the"])), reverse=True)[:3])
    print("  puppy nearest among toy vocabulary + animals:", [(w, round(c, 3)) for c, w in r])

# Margins we are willing to assert
for n in models:
    w = {x: V[n][i] for i, x in enumerate(WORDS)}
    assert cos(w["dawn"], w["dusk"]) > cos(w["dawn"], w["king"]) + 0.1, n
    assert cos(w["king"], w["queen"]) > cos(w["king"], w["dawn"]) + 0.1, n
    # The counted and the distilled spaces do NOT agree (M2V is even inside the shuffled-label null): only assert "far from agreement".
    assert row_rho(Cs["PPMI-SVD d=5"], Cs[n]) < 0.5, n
    assert cos(w["dawn"], w["dusk"]) < 0.9 and cos(w["breaks"], w["falls"]) < 0.9, n   # the toy text gives 0.997 and 0.999
assert row_rho(Cs["potion-base-8M"], Cs["M2V-MiniLM-L6"]) > 0.4   # two distilled tables agree with each other far more than with the counts
print("asserts passed")
