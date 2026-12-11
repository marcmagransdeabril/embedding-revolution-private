"""Helpers of the chapter "One Space or Many?": the spaces, the vocabulary and the statistics of the chapter "Meaning as Likeness"
(same text, same vocabulary), loaded from that chapter's `utils.py` so that there is one copy of them."""
import importlib.util
from pathlib import Path



def _module(file: str):
    """A module of the chapter "Meaning as Likeness", loaded by path (both chapters have a `utils.py`)."""
    spec = importlib.util.spec_from_file_location("likeness_" + file, Path(__file__).resolve().parents[1] / "meaning_as_likeness" / f"{file}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_likeness = _module("utils")

SPACES = _likeness.SPACES
unit = _likeness.unit
bootstrap_mean = _likeness.bootstrap_mean
neighbour_overlap = _likeness.neighbour_overlap
load_vocab = _likeness.load_vocab
load_simlex = _likeness.load_simlex
pair_scores = _likeness.pair_scores
spearmanr = _likeness.spearmanr
cooccurrence = _likeness.cooccurrence
ppmi = _likeness.ppmi


def spaces():
    """The module that trains PPMI-SVD, SGNS and GloVe (imports torch, so it is loaded only when asked for)."""
    return _module("spaces")
