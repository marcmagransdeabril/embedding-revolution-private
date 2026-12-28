"""Shared helpers for the solution scripts of the objectives (counting, predicting, contrasting, reconstructing): the pinned Project Gutenberg text,
the toy corpus, co-occurrence, PPMI, the truncated SVD, the bootstrap interval and the cosine."""
import hashlib
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

# The numbers in the book (entropies, word counts, nearest neighbours) are computed on this exact text, so it is
# kept in the repository instead of being downloaded. Source: https://www.gutenberg.org/cache/epub/1342/pg1342.txt,
# retrieved 2026-11-10 (identical to the copy used since 2026-11-05). Public domain, with the Project Gutenberg
# header and licence left intact.
BOOK_ZIP = Path(__file__).parent / "data" / "pride_and_prejudice.zip"
BOOK_NAME = "pg1342.txt"
BOOK_SHA256 = "3f6bb9d6f78e0293b56acd4714dd68cb7d6d1d293402031ce9d5a216bcaf9d75"


def load_book() -> str:
    """Lowercased book body (Gutenberg header and licence removed), read from the pinned zip."""
    with zipfile.ZipFile(BOOK_ZIP) as z:
        data = z.read(BOOK_NAME)
    if hashlib.sha256(data).hexdigest() != BOOK_SHA256:
        raise ValueError(f"{BOOK_ZIP} does not contain the pinned text (sha256 mismatch)")
    raw = data.decode("utf-8-sig")
    body = raw.split("*** START OF", 1)[1].split("***", 1)[1].split("*** END OF", 1)[0]
    return body.lower()


def sample(counts: Counter, k: int, rng: np.random.Generator | None = None) -> list:
    """k i.i.d. draws from the empirical distribution p_i = count_i / total."""
    rng = rng or np.random.default_rng(0)
    symbols = list(counts)
    p = np.array([counts[s] for s in symbols]) / sum(counts.values())
    return rng.choice(symbols, size=k, p=p).tolist()


# Toy corpus of the Counting to Geometry section: one sentence per line, no punctuation. `xqzv` and `jwk`
# occur only next to each other, so they carry no information about any other word.
TOY_CORPUS = """the dawn breaks over the hills
the dusk falls over the hills
the dawn breaks over the sea
the dusk falls over the sea
the dawn breaks over the sea
the king wears the crown
the queen wears the crown
the king rules the land
the queen rules the land
the king rules the land
the xqzv jwk
the jwk xqzv jwk
the xqzv jwk jwk xqzv""".split("\n")


def cooccurrence(sentences: list[list[str]], window: int = 1) -> tuple[list[str], np.ndarray]:
    """Vocabulary (sorted) and symmetric matrix C with C[w, c] = number of times c lies within `window`
    words of w, inside the same sentence."""
    vocab = sorted({w for s in sentences for w in s})
    index = {w: i for i, w in enumerate(vocab)}
    counts = np.zeros((len(vocab), len(vocab)))
    for s in sentences:
        for i, w in enumerate(s):
            for j in range(max(0, i - window), min(len(s), i + window + 1)):
                if j != i:
                    counts[index[w], index[s[j]]] += 1
    return vocab, counts


def ppmi(counts: np.ndarray, alpha: float = 1.0) -> np.ndarray:
    """Positive pointwise mutual information in bits, max(0, log2 P(w,c) / (P(w) P_alpha(c))).
    alpha < 1 smooths the context distribution P_alpha(c) ~ count(c)^alpha, which lowers the bonus
    that very rare contexts get."""
    total = counts.sum()
    p_w = counts.sum(1) / total
    p_c = counts.sum(0) ** alpha
    p_c = p_c / p_c.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log2(counts / total / np.outer(p_w, p_c))
    return np.where(counts > 0, np.maximum(pmi, 0), 0)  # unseen pairs (PMI = -inf) and negative PMI become 0


def truncated_svd(m: np.ndarray, d: int) -> np.ndarray:
    """Rows of U_d Sigma_d: the d-dimensional embeddings of the rows of m.
    (The real-text script counting_book_svd.py uses U_d Sigma_d^(1/2) instead, see solution 18.)"""
    u, s, _ = np.linalg.svd(m)
    return u[:, :d] * s[:d]


def bootstrap_interval(x: np.ndarray, resamples: int = 5000, level: float = 0.95, seed: int = 12345) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mean over the first axis of x (the runs: seeds) and the percentile-bootstrap interval of that mean, resampling the runs
    with replacement, elementwise over the other axes. With five runs the interval is a guide to the size of the noise, narrow
    rather than exact."""
    x = np.asarray(x, dtype=float)
    pick = np.random.default_rng(seed).integers(0, len(x), (resamples, len(x)))
    means = x[pick].mean(axis=1)  # (resamples, ...)
    tail = 100 * (1 - level) / 2
    low, high = np.percentile(means, [tail, 100 - tail], axis=0)
    return x.mean(axis=0), low, high


def cosine(u: np.ndarray, v: np.ndarray) -> float:
    """Cosine of the angle between u and v (0 if one of them is the zero vector)."""
    n = np.linalg.norm(u) * np.linalg.norm(v)
    return float(u @ v / n) if n else 0.0


HIERARCHY_WORLD = """the cat eats
the cat sleeps
the dog eats
the dog barks
the bird sings
the bird flies
the bird eats
the animal eats
the animal sleeps
the animal barks
the animal sings
the animal flies""".split("\n")

# The same world with three noise sentences: `xqzv` is no animal, but all its contexts are contexts of `animal` (used only by hierarchy_world.py).
HIERARCHY_WORLD_NOISY = HIERARCHY_WORLD + ["the xqzv eats", "the xqzv sleeps", "the xqzv sings"]


# Larger world with three levels (animal > {mammal, bird} > leaves), generated from frames "the <noun> <verb>", deterministic.
# Every verb is a frame of the noun levels it belongs to: a leaf takes the verbs of animals in general, of its group and its own; a group
# takes its own verbs, the general ones and those of all its leaves; `animal` takes every verb. Each sentence of a leaf is written
# LEAF_REPEAT times (the leaves are the most frequent nouns, the general words are not), each sentence of a group or of `animal` once.
HIERARCHY_TREE = {"animal": {"mammal": ["cat", "dog", "horse", "cow"], "bird": ["sparrow", "eagle", "owl", "duck"]}}
GENERAL_VERBS = ["eats", "sleeps"]
GROUP_VERBS = {"mammal": ["nurses", "runs"], "bird": ["flies", "nests"]}
LEAF_VERBS = {"cat": "purrs", "dog": "barks", "horse": "gallops", "cow": "moos",
              "sparrow": "chirps", "eagle": "soars", "owl": "hoots", "duck": "quacks"}
LEAF_REPEAT = 3


def hierarchy_world_large(leaf_repeat: int = LEAF_REPEAT, general_repeat: int = 1) -> list[str]:
    """Sentences of the larger hierarchy world. leaf_repeat / general_repeat: copies of each sentence of a leaf / of a general noun."""
    out = []
    for group, leaves in HIERARCHY_TREE["animal"].items():
        group_all = GENERAL_VERBS + GROUP_VERBS[group] + [LEAF_VERBS[m] for m in leaves]
        out += [f"the {group} {v}" for v in group_all] * general_repeat
        for m in leaves:
            out += [f"the {m} {v}" for v in GENERAL_VERBS + GROUP_VERBS[group] + [LEAF_VERBS[m]]] * leaf_repeat
    every = GENERAL_VERBS + [v for g in GROUP_VERBS.values() for v in g] + list(LEAF_VERBS.values())
    out += [f"the animal {v}" for v in every] * general_repeat
    return out


HIERARCHY_WORLD_LARGE = hierarchy_world_large()
