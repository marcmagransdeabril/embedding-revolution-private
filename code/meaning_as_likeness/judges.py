"""The judges of the chapter "Meaning as Likeness": the pairs of words that hold each of the eight relations, from WordNet 3.0 and from BATS 3.0,
shared by the gallery (`gallery.py`, `gallery_frequency.py`) and by the questions on relations (`relation_collapse.py`, `relation_far.py`,
`relation_unlabelled.py`), so that a number cited in two sections has one definition.

Each of the 40 relations of BATS adds its pairs to the relation of WordNet that it names (BATS_TO_RELATION), and its encyclopedic family is
the relation encyclopedic, which WordNet does not hold. A pair counts in every relation that it holds. The pairs of neither are those of two
WordNet words that hold none of the eight relations, whichever judge names them.
"""
from __future__ import annotations

import numpy as np

import utils

RANDOM_PAIRS = 200_000
WORDNET = ["inflection", "derivation", "synonym", "antonym", "hypernym", "meronym", "co-hyponym"]  # the seven relations of WordNet
ENCYCLOPEDIC = "encyclopedic"  # what only an encyclopedia holds; no dictionary lists it
RELATIONS = WORDNET + [ENCYCLOPEDIC]  # the relations, whichever judge supplies their pairs
RANDOM = "random pairs"
# The relation that each of the 40 relations of BATS adds its pairs to, by the letter and number that start its name (I01, L07, ...)
BATS_TO_RELATION = {**{f"I{i:02d}": "inflection" for i in range(1, 11)}, **{f"D{i:02d}": "derivation" for i in range(1, 11)},
                    **{f"E{i:02d}": ENCYCLOPEDIC for i in range(1, 11)}, "L01": "hypernym", "L02": "hypernym", "L03": "hypernym",
                    "L04": "meronym", "L05": "meronym", "L06": "meronym", "L07": "synonym", "L08": "synonym", "L09": "antonym",
                    "L10": "antonym"}


def random_pairs(size: int, n: int, seed: int = 0) -> np.ndarray:
    """`n` seeded pairs of distinct words of the vocabulary, drawn uniformly (repeats removed)."""
    rng = np.random.default_rng(seed)
    a = rng.integers(0, size, n)
    return utils.pair_array(zip(a, (a + rng.integers(1, size, n)) % size))


def in_vocab(pairs, index: dict[str, int]) -> np.ndarray:
    return utils.pair_array((index[a], index[b]) for a, b in pairs if a in index and b in index)


def judged_pairs(vocab: list[str], index: dict[str, int]) -> tuple[dict, dict, np.ndarray]:
    """The pairs of every relation of tests 1 and 2 (each relation holds the pairs of every judge that names it, WordNet and the relations
    of BATS that belong to it, and a pair counts in every relation that it holds; and random pairs), the WordNet relations as WordNet
    gives them, and the WordNet coverage of the vocabulary."""
    wordnet, covered = utils.wordnet_relations(vocab)
    pairs = {name: wordnet[name] for name in WORDNET}  # every pair holds every relation that it has, so the sets overlap
    pairs[ENCYCLOPEDIC] = np.zeros((0, 2), dtype=np.int64)
    for relations in utils.load_bats().values():
        for name, rows in relations.items():
            pairs[BATS_TO_RELATION[name[:3]]] = np.concatenate([pairs[BATS_TO_RELATION[name[:3]]], in_vocab(rows, index)])
    for name in RELATIONS:
        pairs[name] = pairs[name][np.unique(utils.pair_keys(pairs[name], len(vocab)), return_index=True)[1]]
    pairs[RANDOM] = random_pairs(len(vocab), RANDOM_PAIRS)
    return pairs, wordnet, covered


def held_pairs(pairs: dict, covered: np.ndarray) -> np.ndarray:
    """The pairs of two WordNet words that hold at least one of the eight relations, each once (n x 2, i < j). An inflected form need
    not be in WordNet itself, so the pairs are restricted to covered words here and not in `judged_pairs`."""
    size = len(covered)
    held = [pairs[name][covered[pairs[name]].all(axis=1)] for name in RELATIONS]
    keys = np.unique(np.concatenate([utils.pair_keys(p, size) for p in held]))
    return np.column_stack([keys // size, keys % size])


def synonyms_antonyms(pairs: dict, covered: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The synonym and the antonym pairs of two WordNet words, from WordNet and BATS together. A pair that is both counts as a synonym
    (synonym before antonym)."""
    size = len(covered)
    syn = pairs["synonym"][covered[pairs["synonym"]].all(axis=1)]
    ant = pairs["antonym"][covered[pairs["antonym"]].all(axis=1)]
    ant = ant[~np.isin(utils.pair_keys(ant, size), utils.pair_keys(syn, size))]
    return syn, ant
