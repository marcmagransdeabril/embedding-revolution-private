# Ground-truth pass: geometry of attention and of the transformer's hidden states

Run for a possible section on what a transformer does to the geometry (meaning_in_context, with pointers from meaning_as_arrangement and meaning_as_difference). The five PDFs were fetched from arXiv into `references/`, entries added to `references.bib`, and the index rebuilt. Read: abstracts and the passages named below, via pdftotext. Proofs were not checked.

## Supported (read in the page text)

- OK    Su et al. 2021 (RoFormer), PDF 1-2: RoPE encodes absolute position with a rotation matrix and puts an explicit relative-position dependency in self-attention. Supports "attention depends on the offset through a rotation". The abstract also claims a decaying inter-token dependency with distance.
- OK    Dong, Cordonnier, Loukas 2021 (ICML), PDF 1-2: without skip connections or MLPs the output of self-attention converges doubly exponentially to a rank-1 matrix; skip connections and MLPs stop it. Theorem for pure attention, under the paper's assumptions (not checked here).
- OK    Geshkovski et al. 2023, PDF 1-3: tokens modelled as interacting particles; clustering emerges in long time; layer normalization constrains particles to the unit sphere; a first phase forms a few clusters, a slower phase merges them until all tokens collapse. An idealised model (simplified attention, continuous time); not a statement about trained LLMs.
- OK    Valeriani et al. 2023 (NeurIPS), PDF 1-2: in protein language models (ESM-2) and an image model (iGPT), the intrinsic dimension rises in the first layers, then falls in the intermediate layers; semantic information is best expressed at the end of the first peak. Not text LLMs.
- OK    Ethayarajh 2019 (already in `references/`; see `notes/meaning_probes.md`): no layer of BERT, ELMo or GPT-2 is isotropic.
- OK    Ji 2026 (CliffordNet), PDF 1 and 12: wedge-only 77.76%, inner-only 78.17%, both 79.05% on CIFAR-100, about 1.63M parameters for the single-product variants. Single dataset; no seeds or error bars reported in the tables read.

## Not supported, or to keep as labelled interpretation

- Rank collapse (Dong) and clustering (Geshkovski) are results for idealised attention. "Trained LLMs do this" is an empirical claim that neither paper makes.
- Valeriani's rise-and-fall of the intrinsic dimension was shown for protein and image models. The wording "language models" needs the 2511.20315 paper, which was not fetched.
- "Attention as a learned asymmetric bilinear form W_Q^T W_K" and "outputs lie in the convex hull of the values" are standard facts from the attention formula. No source in this pass states them; cite the formula from Vaswani et al. or derive them in the text.
- CliffordNet: "Grassmann manifold" and "global understanding emerges" are the author's framing. No wedge-style score for knowledge graphs is tested in the paper; that would be the book's own experiment.

## Not fetched (titles came from a search, not read)

- Riemannian Attention Mechanisms for Transformers (2608.01283), Trajectory Geometry of Transformer Representations Across Layers (2606.09287), Geometry of Decision Making in Language Models (2511.20315), The Mean-Field Dynamics of Transformers (2512.01868). Their arXiv numbers are later than my knowledge; open each before citing.
