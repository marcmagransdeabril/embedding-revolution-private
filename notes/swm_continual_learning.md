# Symbolic world models and continual learning (NeoCognition, December 2026)

Source: NeoCognition Team, "Continual learning is world modeling", https://neocognition.io/blog/continual-learning-is-world-modeling (December 2026). A company blog post by a startup that sells the method (design-partner call at the end); not peer reviewed; no paper or code linked. The page is a client-rendered app and the text was read from its JavaScript bundle, so figures are known only from their captions and alt text. All numbers below are the company's own and were not reproduced.

## Summary

- **Claim.** Continual learning is world modeling: learning a job means building a model of it. For digital work that model should be symbolic and live outside the weights, where an agent can read, test and revise it.
- **Symbolic world model (SWM).** Structured files and code that the agent writes while doing the job, in three parts: a map of the software (states and transitions), knowledge of the business (policies, exceptions, who signs off), and skills (programs that carry out routine steps). Every action is a learning step: work, learn, consolidate into the SWM, use it on the next step.
- **Compressive against expansive.** Markdown memory notes pile up (expansive); the SWM is consolidated (compressive). The post reports that learning cost per task falls with an SWM and rises with memory notes, and that steps per task move from the agent's own actions to skill runs (74 own actions and 5 skill runs on task 1; none of its own and 17 skill runs on task 5, in the replay of Figure 2). Read as System 1 replacing System 2.
- **ApprenticeBench** (new, theirs): a real accounting job in Odoo. 100 apprentice tasks (May to Oct 2026, online learning, expert review), then 100 expert tasks (Nov 2026 to Mar 2027 dated in the post, pure evaluation, new workflows, no feedback). Reported: DeepSeek V4.1 Flash with SWM 86% at $0.14 per task against Opus 5.5 with memory notes 88% at $12.29; Qwen 3.8 27B from 0% to 80% after a $312 learning run; pass@1 against pass^k gap halved.
- **Against fine-tuning.** SFT (given expert trajectories) and RL (given a perfect resettable sandbox, $6,820) leave Qwen at 11% or less. Argument: sparse reward, credit assignment and sample efficiency in the 100-task regime.
- **Public benchmarks.** OSWorld (computer use), AutomationBench, ServeLearnBench: gains, a new state of the art on the first, built by self-exploration without task information or verifiable feedback.
- **Prediction exam.** 150 job questions, many about situations not seen while learning: Opus 5.5 answers 116 with the SWM and 26 without; DeepSeek 111 against 20. Examples are rate history by date, counterfactual events and why-questions about coding rules. This is the post's evidence that the SWM is a model and not a log.
- **Open at the end, in their words.** Hybrid representations, how expertise shapes judgment, integrating digital and physical worlds.

## What I checked

- The three benchmark papers exist on arXiv (checked 2026-12-12 via the arXiv API): AutomationBench (Shepard and Salimans, 2604.18934), ServeLearnBench (Zheng et al., 2610.07792), and the OSWorld paper at 2606.29537, titled **"OSWorld 2.0"** there (Yuan et al.), while the post says "OSWorld 2.1". Either a later revision or an error in the post; unresolved. The post also links an Anthropic system card and an Alibaba blog for Qwen 3.8; neither was opened.
- Not checked: any number above, the Opus 5.5 / Qwen 3.8 / DeepSeek V4.1 model versions, ApprenticeBench itself (no paper found), whether the "state of the art" claim holds on the benchmark's own leaderboard.

## Related work (found, verified on arXiv, none yet read; none is in `references.bib`)

| Theme | Work | Why it matters here |
|---|---|---|
| Skill library as external memory | Voyager, Wang et al. 2023, arXiv 2305.16291 | Executable skills stored and retrieved outside the weights: the closest precedent of the SWM's skills part |
| Workflow memory | Agent Workflow Memory, Wang, Mao, Fried 2024, arXiv 2409.07429 | Induces reusable workflows from experience online |
| Reflection and experience | Reflexion, Shinn et al. 2023, arXiv 2303.11366; ExpeL, Zhao et al. 2023, arXiv 2308.10144 | Verbal lessons stored as text: the "memory notes" baseline, expansive |
| Memory management | MemGPT, Packer et al. 2023, arXiv 2310.08560; Generative Agents, Park et al. 2023, arXiv 2304.03442 | Retrieval and reflection over a growing store |
| Context that grows and collapses | Agentic Context Engineering, Zhang et al. 2025, arXiv 2510.04618 | Treats the same expansive-memory problem with an evolving playbook |
| Self-improvement | Darwin Gödel Machine, Zhang et al. 2025, arXiv 2505.22954 | Self-modifying agents, empirically validated |
| Learning programs as a library | DreamCoder, Ellis et al. 2020, arXiv 2006.08381 | Wake-sleep growth of a symbolic library with a learned neural search: the older neuro-symbolic form of "compress experience into reusable symbols" |
| LLM plus symbolic checker | LLM-Modulo, Kambhampati et al. 2024, arXiv 2402.01817; SymbolicAI, Dinu et al. 2024, arXiv 2402.00854 | The LLM proposes, an external model verifies; the SWM is a learned rather than hand-written verifier/model |
| What a world model is | Ha and Schmidhuber 2018, arXiv 1803.10122; Lake et al. 2016 (arXiv 1604.00289); Vafa et al. 2024, 2025 (in the bib) | Learned latent dynamics against an explicit causal model; Vafa gives a test for coherence |
| Expertise as a model | Chi, Feltovich and Glaser 1981; National Research Council 2000 (the post's own citations) | Expert/novice representation differences |

## Delta against the chapter stubs

What the book has: a neurosymbolic stub that was split into `meaning_and_structure` (binding, tensor products, logic tensor networks, systematicity) and `meaning_and_truth` (reaching "false", neural theorem proving, looking up against remembering), plus `memory_retrieval` (RAG, hybrid search) and `meaning_as_generation`. The old `neurosymbolic_integration` chapter no longer exists as a file.

1. **Where the symbols live.** The stubs treat the symbolic side as vectors that carry structure (VSA, TPR) or as a logic that constrains vectors (LTN). The post is a third arrangement: the symbolic structure is plain text and code outside the model, written by the model, and the neural part only reads and edits it. Not covered in `meaning_and_structure`. Candidate section: "A structure the model writes for itself".
2. **Memory that learns, against memory that stores.** `memory_retrieval` has RAG and hybrid search over a fixed corpus. The post's contrast, expansive notes against a compressive model that is consolidated after each step, is not there. It is also testable at book scale: retrieval over accumulating notes against an updated structured store, on the repository's own claims.
3. **A test of meaning that is not retrieval.** The 150-question prediction exam (unseen situations, counterfactuals, why-questions, the date-dependent rate) is close to the Last Exam idea of Part II: can the store answer what it was never told, not only what it recorded? It matches the stub's Goal 4 on negation and multi-hop questions, with the same caveat: the author of the questions is the author of the system.
4. **"Reaching false".** The SWM keeps rules with dates and exceptions (a rate valid from a notice date, a contact who has left), which are verdicts of entailed, refuted or undetermined by a time-indexed store. Useful example for `sec-reaching-false`: "undetermined" versus "refuted" is a design choice in the SWM answers (the no-SWM answer says it cannot state the rate; that is "undetermined", correctly).
5. **Fine-tuning against external structure.** Not in the stubs: the argument that gradient learning fits the low-data, changing-rules regime badly. Supports the book's thread on what must be in the weights and what outside, and echoes the poverty-of-the-stimulus section in reverse.
6. **Symbolic world model against learned latent model.** `meaning_as_generation` has density models and decoder geometry; world models (Ha and Schmidhuber, JEPA in `meaning_across_senses`) are latent and continuous. The post argues digital worlds need symbolic models. Candidate comparison for the generation chapter: a latent model predicts the next state; an SWM states the rule and can be audited and corrected by a human.
7. **Auditability.** Plain-text knowledge that experts can read and correct is a property the vector chapters lack. Worth a sentence in the answer of `meaning_and_structure`.

Caution for any use in the book: the post is a vendor claim, the models and benchmark versions are as stated by it, and the numbers are not independent. The book states durable mathematics and treats named systems as dated case studies (see `index.qmd`); the post belongs in that category.
