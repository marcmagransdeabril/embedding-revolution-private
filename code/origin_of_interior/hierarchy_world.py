"""A curved space, question 1: a toy world with a hierarchy. The company of `animal` contains that of each member, and a symmetric score cannot say so."""
import numpy as np

from utils import HIERARCHY_WORLD_NOISY, cooccurrence, cosine, ppmi, truncated_svd

vocab, counts = cooccurrence([line.split() for line in HIERARCHY_WORLD_NOISY], window=1)
index = {w: i for i, w in enumerate(vocab)}
contexts = {w: {vocab[j] for j in np.nonzero(counts[index[w]])[0]} for w in vocab}  # the words that stand next to w


def included(a: str, b: str) -> float:
    """Share of the contexts of `a` that are also contexts of `b`."""
    return len(contexts[a] & contexts[b]) / len(contexts[a])


MEMBERS = ["cat", "dog", "bird", "xqzv"]   # xqzv: the noise word, which is not an animal
print("contexts of animal:", sorted(contexts["animal"]))
for m in MEMBERS:
    print(f"{m:5s} contexts {sorted(contexts[m])}   share of {m} in animal = {included(m, 'animal'):.2f}   share of animal in {m} = {included('animal', m):.2f}")

e = truncated_svd(ppmi(counts), 4)
print("cosine of the embeddings (PPMI-SVD, d = 4), identical in both directions:")
for m in MEMBERS:
    print(f"  cos({m}, animal) = {cosine(e[index[m]], e[index['animal']]):.2f}   cos(animal, {m}) = {cosine(e[index['animal']], e[index[m]]):.2f}")
print(f"  cos(cat, dog) = {cosine(e[index['cat']], e[index['dog']]):.2f}   cos(cat, bird) = {cosine(e[index['cat']], e[index['bird']]):.2f}")
for w in ["the", "eats"]:                       # control: words that stand next to the nouns, not next to what stands next to `animal`
    print(f"  {w}: share of {w} in animal = {included(w, 'animal'):.2f}   share of animal in {w} = {included('animal', w):.2f}   cos({w}, animal) = {cosine(e[index[w]], e[index['animal']]):.2f}")
norms = {w: float(np.linalg.norm(e[index[w]])) for w in ["animal"] + MEMBERS}
print("norms:", {k: round(v, 2) for k, v in norms.items()})
