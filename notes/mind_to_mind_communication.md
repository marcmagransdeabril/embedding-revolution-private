
# Direct communication between latent spaces (and minds): research map

Speculative-side note. Question: if two minds each have their own embedding space, what could they send each other to share meaning directly, without going through ordinary language? Written 2026-12-12 from web searches.

**Reading status.** Everything below comes from titles, abstracts and search snippets, not from reading the papers. Claims marked (abstract) are quoted or paraphrased from an abstract. Claims marked (background) are from my own prior knowledge and need checking before they go into a chapter. Entries marked [bib] are already in `references.bib`. Entries marked [new] are not (checked only for Huh, Kornblith, Moschella, vec2vec and Conneau).

## 0. Core argument (my framing, not a literature claim)

- Coordinates are gauge. Any invertible reparametrization of a latent space can leave its function unchanged, so a space has no canonical basis to transmit in.
- What survives a change of coordinates is relational (similarities, neighbourhoods), behavioural (what the space does), or anchored (a profile against shared reference items).
- Every method below needs something outside the two minds: shared anchors, paired data, a common corpus, a common world, or an interaction loop. None achieves "pure" transfer.

## 1. Classical precedent: aligning word-embedding spaces across languages

The oldest concrete case of "two independently trained spaces, one meaning".

- **Mikolov, Le, Sutskever (2013), Exploiting Similarities among Languages for Machine Translation.** arXiv:1309.4168. A linear map between monolingual spaces, learned from a small bilingual dictionary (abstract). [new]
- **Smith et al. (2017), Offline bilingual word vectors, orthogonal transformations and the inverted softmax.** arXiv:1702.03859. Argues for orthogonal (Procrustes) maps. [new]
- **Conneau et al. (2018), Word Translation Without Parallel Data (MUSE).** arXiv:1710.04087. Aligns monolingual spaces with no dictionary, using adversarial training plus Procrustes refinement. Works for distant pairs such as English–Chinese (abstract). [new]
- **Ruder, Vulić, Søgaard (2019), A Survey of Cross-lingual Word Embedding Models.** arXiv:1706.04902. Main theme (abstract): many seemingly different models optimize the same objective. [new]
- **Søgaard, Ruder, Vulić (2018), On the Limitations of Unsupervised Bilingual Dictionary Induction.** arXiv:1805.03620. Unsupervised alignment fails for morphologically rich languages, for different domains and for different embedding algorithms (abstract). [new]
- **Vulić et al. (2020), Are All Good Word Vector Spaces Isomorphic?** arXiv:2004.04070. Methods assume approximate isomorphism and fail on non-isomorphic spaces (abstract). Directly relevant to "the rotation story is an approximation". [new]

Take-away: the "just a rotation" picture works for related languages and similar training, and degrades otherwise. This is the empirical basis for the limits of the linear-map idea.

## 2. Measuring whether two spaces are "the same"

- **Kornblith et al. (2019), Similarity of Neural Network Representations Revisited.** ICML. CKA, a similarity index that compares representational similarity matrices; it can identify correspondences between networks trained from different initializations, unlike CCA (abstract). [bib: kornblith2019similarity]
- **Bansal, Nakkiran, Barak (2021), Revisiting Model Stitching to Compare Neural Representations.** NeurIPS, arXiv:2106.07682. Revives Lenc & Vedaldi (2015): join the bottom of model A to the top of model B through a simple trainable layer, and measure how well the result works. Argued to reveal aspects of representations that CKA cannot (abstract). [new]
- **Critique of CKA.** arXiv:2210.16156: CKA values can be manipulated without substantial change in functional behaviour (abstract). Relevant: a structural similarity score and functional interchangeability are different things. [new]
- Haxby-style hyperalignment (section 5) is the neuroscience analogue.

## 3. Anchor-based, relational, "latent space communication" (Rodolà / Locatello group)

Closest to the idea "describe a concept by its similarity profile to shared anchors".

- **Moschella, Maiorca, Fumero, Norelli, Locatello, Rodolà (2023), Relative Representations Enable Zero-Shot Latent Space Communication.** ICLR, arXiv:2209.15430. Each sample is represented by its similarities to a set of anchors. The representation is invariant to latent isometries and rescalings, so it enables zero-shot model stitching (abstract). [new]
- **Maiorca et al. (2023), Latent Space Translation via Semantic Alignment.** NeurIPS, arXiv:2311.00664. Directly estimates a transformation between two latent spaces from a set of paired anchors; this allows stitching encoders and decoders without extra training (abstract). [new]
- **Cannistraci, Moschella, et al. (2023), Bootstrapping Parallel Anchors for Relative Representations.** arXiv:2303.00721. How to obtain anchors when no parallel set is given. (Author list not verified.) [new]
- **Norelli et al. (2023), ASIF: Coupled Data Turns Unimodal Models to Multimodal without Training.** NeurIPS, arXiv:2210.01738. Two single-modality encoders plus a modest set of image–text pairs give a common space with no training; the "model" is the encoders plus the stored embedded pairs (abstract). Anchors-as-memory. [new]
- **Maiorca et al. (2024), Latent Space Translation via Inverse Relative Projection.** arXiv:2406.15057. The snippet distinguishes two routes: (i) map each space independently into a shared relative one; (ii) estimate a direct transformation from source to target. Useful taxonomy. [new]
- **Latent Communication in Artificial Neural Networks.** arXiv:2406.11014. Appears to be a thesis or overview of this line (not verified). [new]
- Follow-ups seen in snippets, not read: *Relative Representations: Topological and Geometric Perspectives* (arXiv:2409.10967); *Improving Relative Representations with Learned Anchors and Whitened Inner Products* (arXiv:2605.30596); *Mapping representations in RL via Semantic Alignment for Zero-Shot Stitching* (arXiv:2503.01881), the same idea applied to RL agents.

## 4. Universal structure: why translation might work at all

- **Huh, Cheung, Wang, Isola (2024), The Platonic Representation Hypothesis.** ICML, arXiv:2405.07987. As models scale, their representations across architectures, objectives and modalities are conjectured to converge toward a shared statistical model of reality (abstract). [bib: huh2024platonic]
- **Jha, Zhang, Shmatikov, Morris (2025), Harnessing the Universal Geometry of Embeddings (vec2vec).** arXiv:2505.12540. Unsupervised translation between text-embedding spaces of different models, via a shared latent space, with adversarial and cycle-consistency losses and no paired data. High cosine similarity between translated and true embeddings across different architectures, sizes and training sets (abstract). Presented as support for the Platonic hypothesis. Security implication: embeddings in "anonymised" vector stores can leak information after translation (secondary source; not verified in the paper). Author list from memory (background). [new]
- **Dar (2025), mini-vec2vec.** arXiv:2510.02348. A cheaper, more stable linear alternative to vec2vec (abstract). [new]
- **Caveats and refinements seen in snippets, not read (check dates and authors before citing):** *What Converges in the Platonic Representation Hypothesis? Structure over Geometry* (arXiv:2609.27252), which says capacity trends in global similarity measures largely disappear after calibration and that what converges may be only local neighbourhood structure; *Revisiting the Platonic Representation Hypothesis: An Aristotelian View* (arXiv:2602.14486); *Examining Cross-modal Representational Convergence at Scale* (arXiv:2604.18572); *Evidence for the Platonic Representation Hypothesis* (arXiv:2612.09309).

Why it matters for the book: if convergence is real, the universal part could be translated cheaply and the idiosyncratic residue is the "untranslatable". The caveat papers suggest the shared part is the neighbourhood structure, not the global geometry. That fits "meaning as arrangement".

## 5. Brains: the same problem in biological minds

- **Haxby et al. (2011), A Common, High-Dimensional Model of the Representational Space in Human Ventral Temporal Cortex.** Neuron 72:404–416. Hyperalignment: rotate each subject's voxel space into a common model space, preserving the geometry of activity patterns. [new]
- **Haxby, Guntupalli, Nastase, Feilong (2020), Hyperalignment: Modeling shared information encoded in idiosyncratic cortical topographies.** eLife 9:e56601. Shared information is carried by idiosyncratic topographies, and a common high-dimensional space captures it (abstract). [new]
- **Guntupalli et al. (2016), A Model of Representational Spaces in Human Cortex.** Cerebral Cortex. Searchlight hyperalignment (abstract). [new]
- **Cross-subject decoding with simple alignment.** arXiv:2309.00627. Cross-subject decoding works with a small set of shared stimuli (abstract). Here the shared stimuli are literally the anchors. [new]

This is the nearest literal "mind to mind" case: two brains are already two idiosyncratic coordinate systems, and the field's solution is a common space learned from a shared stimulus set.

## 6. Emergent communication: negotiate the code instead of transmitting it

- **Lazaridou, Peysakhovich, Baroni (2017), Multi-Agent Cooperation and the Emergence of (Natural) Language.** ICLR, arXiv:1612.07182. Referential game: a sender sees a target among images and sends a message from an arbitrary vocabulary; a receiver must pick the target. Agents coordinate, and changes to the game make the induced "word meanings" better reflect intuitive semantics (abstract). [new]
- **Havrylov & Titov (2017)** and **Lazaridou et al. (2018), Emergence of Linguistic Communication from Referential Games with Symbolic and Pixel Input.** arXiv:1804.03984 (abstract-level only). [new]
- **Cao et al. (2018), Emergent Communication through Negotiation.** arXiv:1804.03980. Self-interested agents can negotiate over a grounded channel but not an ungrounded one (abstract). [new]
- **Foerster et al. (2016)** and **Jaques et al. (2019)** (MARL communication; arXiv:1810.08647). Jaques et al. is an influence-reward approach. (Background, not verified.) [new]
- **Lewis (1969), Convention.** Signaling games, the philosophical ancestor (background). [new]
- **Eccles et al. (2019), Biases for Emergent Communication in Multi-agent RL.** arXiv:1912.05676. Inductive biases for positive signalling and positive listening make learning easier (abstract). [new]

Take-away: meaning is established by interaction under a task, which supports the "dialogue, not table" view. A known weakness of this literature (background): emergent codes are often not compositional and do not resemble natural language.

## 7. Newest line: LLM agents talking in latent space (2025–2026)

The engineering version of "telepathy": skip text, send hidden states or KV-caches. All are very recent; none was read, and all details below are from abstracts or snippets.

- **Fu et al., Cache-to-Cache (C2C): Direct Semantic Communication Between Large Language Models.** arXiv:2510.03215, ICLR 2026. A neural network projects and fuses the source model's KV-cache into the target's; works between heterogeneous models (abstract). [new]
- **Interlat: Enabling Agents to Communicate Entirely in Latent Space.** arXiv:2511.09149. Sends the last hidden states as a "thought"; motivated explicitly by telepathy (abstract). [new]
- **LatentMAS: Latent Collaboration in Multi-Agent Systems.** arXiv:2511.20639. Training-free collaboration in continuous latent space (abstract). [new]
- **Latent Space Communication via K-V Cache Alignment.** arXiv:2601.06123. Learns a shared k-v space with adapters per model; also transfers soft prompts between models (abstract; tested on Gemma-2). [new]
- **Beyond tokens: a unified framework for latent communication in LLM-based multi-agent systems.** arXiv:2606.05711. Survey or framework; frames the options as embeddings, hidden states or KV-caches (abstract). A good entry point for this line. [new]
- **Latent Communication Between Language Model Agents: Channels, Alignment, and the Limits of Text.** arXiv:2607.14103. Hypothesis: a model's world model may exceed what text can express (abstract). [new]
- Others seen in snippets: *Training-free Hidden-state Alignment for Latent Communication* (arXiv:2608.13317); *Dual-Cache Latent Space Communication between Heterogeneous Language Models* (arXiv:2608.20617); *Think Before You Speak: Training-Free Latent Communication* (arXiv:2610.16165).

Observation (mine): this line reuses the alignment machinery of sections 1–4 (adapters, projections, shared spaces), and the "shared anchor" is the shared input context. C2C is said to need both models to read the same input (snippet of arXiv:2608.20617), which is the grounding requirement again.

## 8. Synthesis: families of solutions

| Family | What is sent | What must be shared | Representative work |
|---|---|---|---|
| Direct map | coordinates, plus a learned map | paired data or anchors | Mikolov 2013; Maiorca 2023; C2C |
| Unsupervised map | coordinates, plus an inferred map | assumed near-isomorphism or universality | MUSE; vec2vec |
| Relative / anchor description | similarity profile against anchors | the anchor set | Moschella 2023; ASIF |
| Common model space | projection into a learned common space | a shared stimulus set | hyperalignment |
| Negotiated code | arbitrary signals | a task and a feedback loop | Lazaridou 2017 |
| Behavioural / generative | a sample, a sentence, an action | a world and a perceptual channel | ordinary language |

## 9. Open questions for a speculative section

- How much is universal and how much idiosyncratic? The "structure over geometry" papers suggest neighbourhoods transfer and global geometry does not.
- Minimal anchor set: how many anchors, and what kind, are needed? Parallel-anchor bootstrapping (section 3) is a first step.
- Non-isomorphism as formal untranslatability: Vulić et al. 2020 shows it in word spaces. Is there a topological version for richer latent spaces?
- Does the shared-input requirement of C2C-type methods mean latent communication is only ever about a shared situation?
- Dialogue versus table: negotiated alignment can repair errors as it goes; static maps cannot.
- Security and privacy: if spaces can be translated without paired data (vec2vec), a "private" embedding is not private.

## 10. To verify before citing

- Read the abstracts and key sections of the 2025–2026 arXiv papers; their IDs and dates come from search snippets.
- Confirm author lists marked "from memory" or "not verified".
- Check whether `references.bib` has Mikolov, Conneau, Moschella, Bansal, Haxby, Lazaridou; the grep found only Huh and Kornblith among those searched.
- Connection to existing chapters: `chapters/one_space_or_many`, `meaning_as_arrangement`, and the Rice/behavioural-embedding material in `symbols_without_interior`. I have not read those chapters.

## 11. Status update (2026-12-12)

Downloaded to `references/` and added to `references.bib` (citation keys): mikolov2013exploiting, conneau2018word, sogaard2018limitations, vulic2020good, maiorca2023latent, norelli2023asif, jha2025universal, bansal2021revisiting, lazaridou2017multiagent, haxby2011common, fu2026cache. Cited in `chapters/universal_translator.qmd` (`@sec-ut-mind-to-mind`). Metadata (authors, years) taken from arXiv; venues (ICLR, NeurIPS, ACL, EMNLP, Neuron) from memory and snippets, so check them. Not yet downloaded: Smith 2017, Ruder survey, Haxby 2020 eLife, Guntupalli 2016, Cannistraci et al. (bootstrapping anchors), Lewis (1969, a book), and the 2026 latent-communication papers. The papers were checked only at the passages cited in the chapter.

## 12. Full readings (2026-12-12, by reading agents; main texts, appendices partly)

Read: vec2vec, Huh, Groger, Koepke; Mikolov, Conneau, Sogaard, Vulic; Moschella, Maiorca, ASIF, Bansal, Kornblith; Lazaridou, Haxby, Cache-to-Cache. Findings are folded into `@sec-ut-mind-to-mind`. Points to remember:

- vec2vec: same corpus domain on both sides, text embedders only; same-backbone pairs are trivial (identity gets top-1 1.00); MIMIC top-1 0.01-0.13 for many cross-backbone pairs; CLIP pairs near zero; hard pairs converged in 3 of 15 seeds; headline numbers are best-of-N; no different-domain training. Venue seen in the PDF header: NeurIPS 2025 (bib entry is still `@misc`; update after checking).
- Convergence is coarse: Huh 0.16 mutual-kNN; Groger: neighbour identity, not distances; Koepke: fixed-k cross-modal alignment collapses at 15M gallery, within-modality stays 0.35-0.62.
- Cross-lingual: failure conditions (morphology, domain, algorithm, corpus size, training length) in Sogaard 2018 and Vulic 2020; no formal notion of untranslatability anywhere.
- Anchors: 300-768 (Moschella), about the latent dimension and still improving at 1500 (Maiorca); no bound derived.
- Shared input world in every case (images, film, tokens, anchors); no experiment with different inputs for the two sides.
- Unreconciled: Cache-to-Cache 2.5x speedup in the abstract vs per-pair figures in the text; Bansal's CKA "can be 0" cell is cited from Nguyen et al. and not verified; Soegaard rho 0.89 (Pearson or Spearman) not stated.
- Not read: appendices of several papers, Haxby supplement, Gröger/Koepke appendices F-G.

## 13. Second round of readings (2026-12-12)

Added to `references/` and `references.bib`: smith2017offline, ruder2019survey, haxby2020hyperalignment, du2025interlat, zou2026latentmas, dery2026kvalign, wenzel2026latent, liu2026beyondtokens; jha2025universal is now `@inproceedings` (NeurIPS 2025, confirmed in the PDF). Author lists for Interlat and LatentMAS are "and others" in the bib; complete them.

- Smith 2017: orthogonality is justified by self-consistency of map and inverse (a design argument); 1% (unconstrained) vs 40% (orthogonal) with identical-string seeds; English-Italian only.
- Ruder survey: mapping approaches are the base of all unsupervised methods; fail for distant pairs; linear assumption "overly simplistic"; "not clear if there is even a definition of words that make words commensurable across languages". Sections 7-8, 10-11 not read in detail.
- Haxby 2020: shared content is the geometry of pattern vectors, idiosyncratic content is the topography; rich naturalistic stimuli generalise, controlled ones do not; connectivity hyperalignment needs no shared stimulus (bsMVPC 10.4% vs 13.7%); residual differences are reliable and predict traits; no minimum data amount stated.
- LLM latent communication: LatentMAS same-model only (gains over TextMAS +2.8%/+4.6% on average, mixed signs; 14.6% is vs single agent); Interlat needs a trained adapter and a fine-tuned receiver, one trained cross-family pair, ties with CoT on LLaMA; Dery uses toy Gemma-2 (100M-400M, same d_model 960 and vocabulary), NLL only, no text baseline; Wenzel: text >= latent, 92% retrieval at 140 anchors on n=25 held-out, Platonic claim is overreach; the survey (Liu) misdescribes Interlat and LatentMAS as training-free/learned projection respectively and concludes there is no universal latent advantage.
- To check before quoting: LatentMAS Table 1 spot values (parsed from layout); Interlat/LatentMAS venues; Dery figure values (read from a low-resolution render).
