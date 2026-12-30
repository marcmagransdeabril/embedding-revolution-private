"""A curved space, question 1: the toy corpus has a hierarchy. The company of `sovereign` contains that of `king` and `queen`, and a symmetric score cannot say so."""
import numpy as np

from utils import TOY_CORPUS, cooccurrence, cosine, ppmi, truncated_svd

D = 4  # dimension of the PPMI-SVD embeddings (the singular values 5.19 and 5.18 of the third and fourth patterns are not split by this cut)
vocab, counts = cooccurrence([line.split() for line in TOY_CORPUS], window=1)
index = {w: i for i, w in enumerate(vocab)}
contexts = {w: {vocab[j] for j in np.nonzero(counts[index[w]])[0]} for w in vocab}  # the words that stand next to w


def included(a: str, b: str) -> float:
    """Share of the contexts of `a` that are also contexts of `b`."""
    return len(contexts[a] & contexts[b]) / len(contexts[a])


e = truncated_svd(ppmi(counts), D)
PAIRS = [("king", "sovereign"), ("queen", "sovereign"), ("king", "queen"), ("dawn", "sovereign"), ("xqzv", "sovereign")]
for w in ("king", "queen", "sovereign", "dawn", "dusk", "xqzv"):
    print(f"{w:7s} contexts {sorted(contexts[w])}")
print(f"\n{'pair':16s}{'share of first in second':>26s}{'share of second in first':>26s}{'cosine (d = ' + str(D) + ')':>16s}")
for a, b in PAIRS:
    print(f"{a + '-' + b:16s}{included(a, b):26.2f}{included(b, a):26.2f}{cosine(e[index[a]], e[index[b]]):16.2f}")

# Contexts shared by every combination of king, queen and sovereign (tbl-hierarchy-overlap), and by the control word dawn.
print()
for group in (("king",), ("queen",), ("sovereign",), ("king", "queen"), ("king", "sovereign"), ("queen", "sovereign"), ("king", "queen", "sovereign"),
              ("dawn",), ("dawn", "sovereign"), ("dawn", "king"), ("dawn", "king", "sovereign")):
    shared = set.intersection(*(contexts[w] for w in group))
    print(f"{' & '.join(group):26s}{len(shared)}  {sorted(shared)}")

# The rule of the text: all the contexts of the first word are contexts of the second, and not the reverse.
assert included("king", "sovereign") == included("queen", "sovereign") == 1.0 and included("sovereign", "king") == 0.75
assert included("king", "queen") == included("queen", "king") == 1.0
for control in ("dawn", "dusk", "xqzv"):
    assert included(control, "sovereign") == 0.5 and included("sovereign", control) == 0.25
# The cosine is symmetric and cannot say which of the two words covers the other.
assert cosine(e[index["king"]], e[index["sovereign"]]) == cosine(e[index["sovereign"]], e[index["king"]])
