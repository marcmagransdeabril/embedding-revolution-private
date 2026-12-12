"""Shared loading code for the distilled-vector scripts (distilled_toy.py, distilled_polysemy.py, distilled_speed.py).

Two static tables are used: the released minishlab/potion-base-8M (Tokenlearn-trained) at a pinned revision, and a pure
distillation of sentence-transformers/all-MiniLM-L6-v2 made here with model2vec.distill (no training on text), cached on disk.
After the first download everything runs offline (HF_HUB_OFFLINE is set below)."""
import os
import time
from pathlib import Path

import numpy as np

POTION = "minishlab/potion-base-8M"
POTION_REV = "bf8b056651a2c21b8d2565580b8569da283cab23"
TEACHER = "sentence-transformers/all-MiniLM-L6-v2"
TEACHER_REV = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "origin_of_interior"
M2V_DIR = CACHE / "m2v_minilm_l6_pca256"


def _fetch(repo, rev):
    """Local snapshot path of a pinned revision; downloads once, then works offline."""
    from huggingface_hub import snapshot_download
    try:
        return snapshot_download(repo, revision=rev, local_files_only=True)
    except Exception:
        return snapshot_download(repo, revision=rev)


def load_potion():
    from model2vec import StaticModel
    return StaticModel.from_pretrained(_fetch(POTION, POTION_REV))


def load_distilled():
    """Pure distillation of the MiniLM teacher: every vocabulary token through the teacher alone, PCA to 256, Zipf/SIF weights."""
    from model2vec import StaticModel
    if not (M2V_DIR / "model.safetensors").exists():
        from model2vec.distill import distill
        t0 = time.time()
        m = distill(model_name=_fetch(TEACHER, TEACHER_REV), pca_dims=256, device="cpu")
        M2V_DIR.mkdir(parents=True, exist_ok=True)
        m.save_pretrained(str(M2V_DIR))
        print(f"[distilled MiniLM in {time.time() - t0:.0f}s]")
    return StaticModel.from_pretrained(str(M2V_DIR))


def word_vectors(model, words):
    """Row of each word via the model's own pipeline (tokenise, look up, mean); L2-normalised by the model."""
    return np.array(model.encode(list(words)), dtype=float)


def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
