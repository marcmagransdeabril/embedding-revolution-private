# Supervised and unsupervised learning in the book: where do they fit, and is there a chapter?

Status: exploration, started 2026-12 (author's question: "should we have a chapter of supervised learning, and how does supervised against unsupervised fit in the whole book? I do not have a clue how to start."). Nothing here is decided. Related: `tmp/findings.md` (sections 8 to 10), `notes/question_tree.md`, the epilogue section `sec-likeness-ceiling`.

## 1. Where the question came from

While rewriting the Gaussian section of `chapters/origin_of_interior.qmd` we met three kinds of work on inclusion between words:

- Word2Gauss and Word2Box: learned from raw text, with a margin loss.
- DIVE: learned from raw text, with a loss that is a PMI-based matrix factorization (SGNS with a shift).
- Dasgupta et al. 2020 (Gumbel boxes): learned from the labelled edges of a graph (WordNet), with cross-entropy, and the best numbers on that graph.

They are not comparable, because the supervision is different. The author's wish for the section is unsupervised, with a principled loss. The question that follows is what the supervised case would add, and where the book should say so.

## 2. What the book already says about it

Found by searching the chapters and notes (not a complete audit):

- **The epilogue (`sec-likeness-ceiling`, status idea, with an OPEN comment dated 2026-11-26)** already has the central distinction. It defines three levels of supervision. At the first the loss sees only running text (counting, predicting, masked words). At the second it sees pairings that people made for another purpose (a caption and its image, a sentence and its translation). At the third it sees labels that people wrote for the task (entailment, similarity scores). The first is called the floor and the best available models the ceiling. The reason given: at the third level "the judge is inside the loss", so nearness is built in and not found, and the test needs a judge that was held out.
- **`zoo_of_models.qmd`** says the sentence encoders differ from SGNS "in what supervises them" and describes supervised and unsupervised SimCSE.
- **`meaning_as_difference.qmd`** has supervised probes: classification of vector differences into relation types, and the control that test pairs share no word with the training pairs (it cites Levy et al. 2015 on supervised lexical inference).
- **`meaning_and_truth.qmd`** compares supervised probes of truth with unsupervised directions (Burns et al.).
- **`universal_translator.qmd` and `notes/mind_to_mind_communication.md`** use unsupervised alignment against supervised dictionaries.
- **`notes/function_of_physical_systems.md`** notes that hardware reverse engineering is supervised (GNN-RE), which a Borg Cube setting does not have.

So the idea is spread through the book and named once, in the epilogue. There is no place where it is stated for a reader of Part I, and the chapters do not carry it as a labelled property of each model.

## 3. A first vocabulary (proposal)

Two axes, so that "supervised" stops meaning several things.

**Axis A, where the signal comes from** (the three levels of the epilogue):
1. Text only: the target is a function of the text itself (counts, the next word, a masked word, a reconstruction). Often called unsupervised or self-supervised. Decide one word for the book: in word embeddings, predicting the context is self-supervised in the strict sense, since the labels come from the data. "Unsupervised" is the term in the Word2Gauss, DIVE and Word2Box papers.
2. Natural pairings: a caption and its image, a sentence and its translation. No one labelled for the task.
3. Task labels: entailment, similarity scores, WordNet edges, hypernym pairs.

**Axis B, where the judge sits:** inside the loss (the model is trained on what it is evaluated on), or held out (different pairs, different words, a different source). A result with the judge in the loss shows capacity, not discovery.

The inclusion example uses both axes. Fitting boxes to the ground-truth shares of the toy corpus is level 3 with the judge in the loss: it shows that a geometry can hold the structure. Learning boxes from windows is level 1: it shows whether the text carries the structure. Dasgupta et al. is level 3 on WordNet, evaluated on held-out edges of the same graph. The held-out judge is the point.

## 4. First pass: where the book's models sit (to be checked)

From `notes/question_tree.md`. The classification is mine and unchecked against the zoo pages.

| Model | Chapter | Level of the loss | Judge in the loss? |
|:---|:---|:---|:---|
| PPMI-SVD | origin, likeness, arrangement | 1, text only | no |
| NNLM | origin | 1 | no |
| SGNS | many chapters | 1 | no |
| Word2Gauss, boxes, DIVE (candidates) | origin | 1 | no |
| Poincaré embeddings | region | to check: the original trains on the edges of a graph, so level 3 | yes if trained on WordNet |
| Poincaré GloVe | origin | 1 | no |
| CLIP | senses | 2 | no |
| SBERT | retrieval, scales | 3 (NLI labels) | yes, for the similarity judges that overlap NLI |
| SimCSE | zoo | 1 (unsupervised version) or 3 (supervised version) | depends |
| BERT, GPT-2 | context, truth | 1 | no |
| BM25 | retrieval, truth | no learning | no |
| TransE | difference | 3 (graph triples) | yes |
| tensor product, LTN | structure | given structure and logic | built in |
| autoencoder, VAE | generation | 1 (reconstruction) | no |

Reading of the table: the book mostly uses level 1 models and says so only when a chapter turns to a level 2 or 3 model (CLIP, SBERT, TransE). The risk is that a chapter's result is attributed to a geometry or a loss when it comes from the labels.

## 5. Three ways to place it

**A. No new chapter.** State the vocabulary in the introduction (or the notation section) and add one line to the model description of each chapter: "level of supervision, judge held out or not". Cheapest, and consistent with the rule that each chapter asks one testable question. Weakness: the lesson that a label buys something and costs something is never demonstrated.

**B. A chapter in Part I (or at the start of Part II).** Candidate question: *what does a label add that company cannot supply, and what does it cost?* It would use the same words and relations as Part I and run the same pairs through models of the three levels, with held-out judges: the relations that text alone cannot tell apart (opposites against synonyms, from the likeness chapter), and inclusion. Costs: the label brings coverage limits, leaks the judge into the loss, and classifiers tend to learn prototypical hypernyms and not the relation (Levy et al. 2015, cited by DIVE). Benefit: it makes the floor and ceiling concrete. It overlaps with the epilogue section, so the epilogue section would move or become the experiment of this chapter.

**C. Keep it in the epilogue.** The section `sec-likeness-ceiling` already frames it. Weakness: the reader meets the floor and ceiling only at the end, after four chapters that assumed the floor.

My leaning (open to the author): A now, because the chapter question and the experiment do not yet exist, and B later if a pilot (section 6) shows a clean result. C is the fallback.

## 6. How to start (a pilot that decides the chapter)

The inclusion study can be the pilot, since it needs both kinds of learning and is already planned.

1. **Capacity** (level 3, judge in the loss, on purpose). Fit a box, a cone, a Gaussian and a non-negative vector of dimension d to the ground-truth context shares of the toy and the large hierarchy worlds. Question: can the geometry hold the inclusion structure, and in how many dimensions? No claim about learning.
2. **Learnability** (level 1). Learn the same geometries from context windows with a principled loss (SGNS with a frequency-discounting shift, as in DIVE, with the box conditional $\log P(w|c)$ as the score), with PMI weighting. Question: does the text carry the inclusion, and is the result above the controls (`dawn`, `xqzv`, the diversity control)?
3. **Held-out judge.** Evaluate both on pairs that were not in the fit (words held out), and compare the count-based baseline (Clarke with PPMI weights: 0.80 against 0.54 for king and sovereign).
4. **Level 3 as the ceiling.** Train the same box with the labelled hypernym pairs and compare with step 2 on held-out pairs. The gap is the answer to "what does a label add?", measured in one place.
5. Decide A, B or C from the size of that gap and from whether the gap is the same for other relations (opposites).

## 7. Questions for the author

- Which term does the book use for level 1: unsupervised or self-supervised?
- Is a result with the judge in the loss admissible in a chapter (as a capacity result) if it is labelled as such?
- Does the book accept supervision from human labels as a source of meaning, or is the floor the thing it cares about (the question of Harris and Firth)? The epilogue says labels are "not cheating if named".
- Should the zoo page of each model state its level and whether the judge is held out? That is the cheapest form of option A.
- Is the pilot of section 6 in the scope of the origin chapter, or does it belong to the region chapter (`meaning_as_region`), which already has a model for hierarchies (Poincaré embeddings)?
