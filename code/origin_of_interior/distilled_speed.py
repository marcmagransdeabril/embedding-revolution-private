"""Borrowing the Company, question 4 (continued): what does a lookup table cost compared with the encoder it came from? Time to embed 10,000 short texts with the table (mean of token vectors) and with the teacher on CPU."""
import os
import re
import time

import numpy as np
import torch

from distilled_common import *
from distilled_common import _fetch
from utils import load_book

rng = np.random.default_rng(0)
sents = [re.sub(r"\s+", " ", s).strip() for s in re.split(r"(?<=[.!?])\s+", load_book())]
short = [s for s in sents if 4 <= len(s.split()) <= 12]
texts = [short[i] for i in rng.choice(len(short), 10_000, replace=len(short) < 10_000)]
cpu = next(l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
print(f"machine: {cpu}, nproc={os.cpu_count()}, torch threads={torch.get_num_threads()}; {len(texts)} texts ({len(set(texts))} distinct, of {len(short)} short sentences) from Pride and Prejudice, mean {np.mean([len(t.split()) for t in texts]):.1f} words")

from sentence_transformers import SentenceTransformer
teacher = SentenceTransformer(_fetch(TEACHER, TEACHER_REV), device="cpu")
res = {}
for n, m in {"potion-base-8M": load_potion(), "M2V-MiniLM-L6": load_distilled()}.items():
    m.encode(texts[:100])
    ts = []
    for _ in range(5):
        t = time.perf_counter(); X = m.encode(texts); ts.append(time.perf_counter() - t)
    res[n] = min(ts); print(f"{n:16s} best of 5: {min(ts):.3f}s  (median {np.median(ts):.3f}s)  -> {X.shape}")
teacher.encode(texts[:64], batch_size=64)
t = time.perf_counter(); Y = teacher.encode(texts, batch_size=64); tt = time.perf_counter() - t
print(f"{'teacher MiniLM-L6':16s} 1 run, batch 64: {tt:.1f}s -> {Y.shape}")
for n, v in res.items():
    print(f"speed-up of {n}: x{tt / v:.0f}")
    assert tt / v > 10, n   # a margin far below the measured ratio
print("asserts passed")
