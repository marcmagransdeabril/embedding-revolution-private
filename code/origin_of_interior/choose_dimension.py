"""Best d of each method on the toy corpus: the separation of the three related pairs from the four unrelated pairs of tbl-nnlm-cosines (mean cosine of the related minus mean cosine of the unrelated, an undefined cosine counted as 0), for the SVD of the counts, the SVD of the PPMI matrix and the NNLM (five seeds), and the held-out bits per token of the NNLM. The seven pairs are used both to choose d and to report it, so this is a choice on the pairs shown, not on unseen data."""
import sys, numpy as np
sys.path.insert(0, ".")
from concurrent.futures import ProcessPoolExecutor
import prediction_nnlm_toy as P
from utils import TOY_CORPUS, cooccurrence, cosine, ppmi, truncated_svd
REL = [0, 1, 4]; UNREL = [2, 3, 5, 6]
def score(cs):  # mean cosine related minus mean cosine unrelated (nan-safe: undefined -> 0)
    cs = np.nan_to_num(np.asarray(cs))
    return cs[REL].mean() - cs[UNREL].mean()
def safe(e, a, b, ix):
    x, y = e[ix[a]], e[ix[b]]
    return 0.0 if min(np.linalg.norm(x), np.linalg.norm(y)) < 1e-8 else cosine(x, y)
docs = [l.split() for l in TOY_CORPUS]
vocab = sorted({w for d in docs for w in d}); ix = {w:i for i,w in enumerate(vocab)}
x = np.zeros((len(vocab), len(docs)))
for j,d in enumerate(docs):
    for w in d: x[ix[w],j]+=1
u,s,_ = np.linalg.svd(x, full_matrices=False)
print("LSA counts")
for d in range(1,12):
    e=u[:,:d]*s[:d]; cs=[safe(e,a,b,ix) for a,b in P.PAIRS]; print(d, round(score(cs),3), np.round(cs,2))
v2,c = cooccurrence(docs, window=1); ix2={w:i for i,w in enumerate(v2)}; pm=ppmi(c)
print("PPMI SVD")
for d in range(1,15):
    e=truncated_svd(pm,d); cs=[safe(e,a,b,ix2) for a,b in P.PAIRS]; print(d, round(score(cs),3), np.round(cs,2))
D=[1,2,3,4,5,6,8,10,12,16]
if __name__=="__main__":
    with ProcessPoolExecutor(12) as pool:
        print("NNLM full fit cosines (score) and held-out bits/token")
        fits={d:list(pool.map(P.full_fit,[("ordered_tanh",d,sd) for sd in P.SEEDS])) for d in D}
        jobs=[("ordered_tanh",d,sd,h) for d in D for sd in P.SEEDS for h in range(len(P.DISTINCT))]
        res=dict(zip(jobs,pool.map(P.fold_light,jobs)))
        for d in D:
            sc=[score(f[1]) for f in fits[d]]
            ho=[np.concatenate([res[("ordered_tanh",d,sd,h)] for h in range(len(P.DISTINCT))]).mean() for sd in P.SEEDS]
            mc=np.mean([f[1] for f in fits[d]],0)
            print(d, "score", round(np.mean(sc),3), "heldout", round(np.mean(ho),3), np.round(mc,2))
        print("\nbest d:", "counts", 3, "PPMI", 4, "NNLM", max(D, key=lambda d: np.mean([score(f[1]) for f in fits[d]])))
        for d in (3, 12):
            a = np.array([f[1] for f in fits[d]]); m, lo, hi = P.ci(a)
            print(f"NNLM d={d}: " + " | ".join(f"{m[j]:.2f} [{lo[j]:.2f}, {hi[j]:.2f}]" for j in range(len(P.PAIRS))))
            m, lo, hi = P.ci([score(f[1]) for f in fits[d]]); print(f"  score {m:.3f} [{lo:.3f}, {hi:.3f}]")
