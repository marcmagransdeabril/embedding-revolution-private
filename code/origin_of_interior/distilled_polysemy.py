"""Borrowing the Company, question 4 (continued): what is lost when a word is taken alone? A distilled table has one row for `bank`; the teacher it came from gives `bank` a different vector in each sentence."""
import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

from distilled_common import *
from distilled_common import _fetch

torch.manual_seed(0)
tables = {"potion-base-8M": load_potion(), "M2V-MiniLM-L6": load_distilled()}
for n, m in tables.items():
    print(f"{n}: pieces of 'bank' = {m.tokenizer.encode('bank', add_special_tokens=False).tokens}")
    B, *R = word_vectors(m, ["bank", "river", "money", "shore", "loan"])
    print("  cos(bank, river/money/shore/loan) =", [round(cos(B, r), 3) for r in R])
    # One row: the same text always gives the same vector, whatever the sentence it came from.
    assert np.allclose(word_vectors(m, ["bank"])[0], word_vectors(m, ["bank"])[0])

path = _fetch(TEACHER, TEACHER_REV)
tok, enc = AutoTokenizer.from_pretrained(path), AutoModel.from_pretrained(path).eval()


def word_state(sentence, word):
    """Last-layer state of the (single-piece) token `word` inside `sentence`."""
    b = tok(sentence, return_tensors="pt")
    with torch.no_grad():
        h = enc(**b).last_hidden_state[0]
    ids = b["input_ids"][0].tolist()
    return h[ids.index(tok.convert_tokens_to_ids(word))].numpy().astype(float)


SENSES = {  # word: (sense A sentences, sense B sentences)
    "bank": (["she sat on the river bank", "the muddy bank of the stream", "fishing from the bank of the river"],
             ["he took a loan from the bank", "the bank approved the money transfer", "she opened an account at the bank"]),
    "bat": (["the bat flew out of the cave at night", "a bat hung upside down in the barn", "the bat ate insects at dusk"],
            ["he swung the bat at the baseball", "the player dropped the bat after the hit", "she hit the ball with a wooden bat"]),
    "bass": (["he caught a large bass in the lake", "the bass swam under the boat", "we grilled a fresh bass for dinner"],
             ["the bass guitar was too loud", "she turned up the bass on the speaker", "the bass line drives the song"]),
}
print("\ncontextual state of the target word in the teacher (last layer), cosines")
print(f"{'word':6s}{'same-sense mean':>17s}{'cross-sense mean':>18s}{'min same':>10s}{'max cross':>11s}")
for w, (A, Bs) in SENSES.items():
    if len(tok.tokenize(w)) != 1:
        print(w, "is split into", tok.tokenize(w)); continue
    SA = [word_state(s, w) for s in A]; SB = [word_state(s, w) for s in Bs]
    same = [cos(x, y) for S in (SA, SB) for i, x in enumerate(S) for y in S[i + 1:]]
    cross = [cos(x, y) for x in SA for y in SB]
    print(f"{w:6s}{np.mean(same):17.3f}{np.mean(cross):18.3f}{min(same):10.3f}{max(cross):11.3f}")
    # Only the mean gap is asserted, and only for bank; ranges overlap (min same < max cross), the separation is modest.
    assert np.mean(same) > np.mean(cross) + (0.1 if w == 'bank' else 0.0), w

print("\nsentence vectors (teacher, mean pooling) vs the table's sentence vector")
from sentence_transformers import SentenceTransformer
st = SentenceTransformer(path, device="cpu")
S = ["the river bank", "the bank loan", "the river shore", "the money loan"]
T = st.encode(S, normalize_embeddings=True)
print("teacher cos(river bank, bank loan) =", round(float(T[0] @ T[1]), 3), "| cos(river bank, river shore) =", round(float(T[0] @ T[2]), 3), "| cos(bank loan, money loan) =", round(float(T[1] @ T[3]), 3))
for n, m in tables.items():
    X = m.encode(S)
    print(f"{n}: cos(river bank, bank loan) = {cos(X[0], X[1]):.3f} | cos(river bank, river shore) = {cos(X[0], X[2]):.3f} | cos(bank loan, money loan) = {cos(X[1], X[3]):.3f}")
print("asserts passed")
