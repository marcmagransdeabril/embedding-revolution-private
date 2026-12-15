# Question tree

Source of truth for the structure of the book (plan: `tmp/plan_tests_refactor.md`, 2026-11-26). Checked by `.github/skills/build-book/scripts/check_question_tree.py` (`make check-tree`). One question per chapter, one or two models per chapter. A model is written `Name:anchor`, where the anchor is its section in `chapters/zoo_of_models.qmd`; a model that is a testbed and not a method has the anchor `testbed`.

Order of the book: symbols and one space or many (no Part), Part I, Part II, Part III, Epilogue (no Part). Row order below is the order of `_quarto.yml`; the chapters outside the Parts other than `last` come before Part I, in the order of their rows.

## Parts

| Part | Title | Test |
|---|---|---|
| I | The Ultimate Librarian | can a computer store and search knowledge by meaning? |
| II | The Last Exam | can a representation be read critically: scale, context, truth, structure and generation? |
| III | The Universal Translator and Borg Cube Research Program | the universal translator, the Borg Cube and the last scientist: no judge exists, and a failure is not informative |

## Chapters

| Part | Chapter | Question | Models | Main text it reuses |
|---|---|---|---|---|
| I | origin_of_interior | where can the interior of a symbol come from, and what does each source assume? | PPMI-SVD:sec-zoo-ppmi-svd, NNLM:sec-zoo-nnlm | the counting, predicting, geometry and borrowing sections of the former embedding-spaces material |
| I | one_space_or_many | do the families of static word embeddings build one space or many? | PPMI-SVD:sec-zoo-ppmi-svd, SGNS:sec-zoo-sgns | the family comparison and the noise floor of one model |
| I | meaning_as_likeness | what can a distance between static vectors say about likeness? | PPMI-SVD:sec-zoo-ppmi-svd, SGNS:sec-zoo-sgns | the refactored likeness chapter |
| I | meaning_as_difference | do the operations between embedding vectors also have meaning? | SGNS:sec-zoo-sgns | the difference stub; Tversky and "Near but Not Alike" from likeness |
| I | meaning_as_direction | do directions in space carry certain semantic qualities? | SGNS:sec-zoo-sgns | the direction stub; steering and SAE kept as candidates |
| I | meaning_as_region | does a region hold a concept better than a point? | SGNS:sec-zoo-sgns, Poincare:sec-zoo-poincare | the region stub |
| I | meaning_as_arrangement | what survives a change of coordinates, and can two static spaces be aligned through it? | SGNS:sec-zoo-sgns, PPMI-SVD:sec-zoo-ppmi-svd | the symmetry and alignment sections of the former arrangement chapter; the loss and many-runs tests from likeness |
| I | meaning_across_senses | does a second sense add meaning beyond the pairing? | CLIP:sec-zoo-clip, SGNS:sec-zoo-sgns | the senses stub; "Built In or Emergent?" from likeness |
| I | memory_retrieval | can the librarian find the passage that answers a question? | BM25:sec-zoo-bm25, SBERT:sec-zoo-sbert | the RAG, approximate-search and hybrid-search sections of truth and scales; the ground-truth evaluation report |
| II | meaning_across_scales | what does a fixed-size vector keep of a text as it grows? | SIF:sec-zoo-sif, SBERT:sec-zoo-sbert | the scales stub; the composition order test |
| II | meaning_in_context | does a word keep its meaning when its situation changes? | BERT:sec-zoo-bert, SGNS:sec-zoo-sgns | the context stub; anisotropy from likeness |
| II | meaning_and_truth | does truth live in the space or must it be looked up? | GPT-2 small:sec-zoo-gpt2, BM25:sec-zoo-bm25 | the truth stub, minus the retrieval sections |
| II | meaning_and_structure | what can a structured store hold that a vector cannot? | tensor product:sec-zoo-tpr, LTN:sec-zoo-ltn | composition (binding, tensor products, LTN), graph versus vector databases, neural theorem proving |
| II | meaning_as_generation | can a space be written to as well as read? | autoencoder:sec-zoo-autoencoder, VAE:sec-zoo-vae | the generation stub; path (straight line, decoder geometry) |
| III | universal_translator | can two systems of communication be aligned from relations alone? | SGNS:sec-zoo-sgns | the ladder of alignments, the platonic-space idea and the FieldSHIFT idea of the former arrangement chapter; the state of the art without parallel data, from the literature |
| III | alien_technology | can an unknown system's function be recovered from its behaviour? | Ashby oscillators:testbed | `notes/function_of_physical_systems.md` and the alien section of the tests chapter |
| III | last_scientist | can the cost of a model and the worth of its answers be counted in the same unit? | description-length accounting:testbed | `notes/ideas.qmd` (idea 21) and the origin chapter's NNLM section |

## Chapters outside the Parts

| Position | Chapter | Question |
|---|---|---|
| first | symbols_without_interior | what would we like to have from a technology of meaning, given that exact meaning is out of reach? |
| last | epilogue | what do current spaces represent, and what is missing? |
