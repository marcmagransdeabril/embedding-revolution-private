---
name: ground-truth-review
description: "Audit factual, mathematical, empirical, attribution, architectural, and taxonomic claims against reference PDFs in references/ using page-level BM25 search and on-demand page evidence verification. Use when: auditing technical claims, fact-checking chapter drafts against references/, verifying citations or bibliography entries, downloading references missing from references/ and refreshing the ground-truth index, searching references for theorems/definitions/benchmarks, or answering where a specific concept is established in the literature."
---

# Ground-Truth Review

Audit factual, mathematical, empirical, attribution, architectural, and taxonomic claims in book chapters against the authoritative literature in `references/`.

## When to Invoke (Triggers)

Invoke this skill whenever:
- **Factual & Technical Claim Verification**: Auditing mathematical theorems, bounds, proofs, equations, empirical benchmark numbers, architectural mechanisms, or historical attributions against primary sources in `references/`.
- **Chapter Draft Fact-Checking**: Reviewing chapter drafts or manuscripts whenever substantive technical assertions are made.
- **Citation & Bibliography Grounding**: Verifying that cited literature in `references/` actually contains and supports what the text attributes to it.
- **Literature Lookups & Queries**: Answering questions regarding where a concept, theorem, definition, formula, or empirical result is defined or proved across the reference library.

## Environment & Python Execution

All indexing, search, and page-rendering tools execute using the repository Python virtual environment (`.venv`):
- **Python Executable**: Use `.venv/bin/python` for CLI invocations (or activate with `source .venv/bin/activate`).
- **Dependencies**: Built on lightweight PyMuPDF (`pymupdf`) and SQLite FTS5 with Porter stemming. No background daemons, GPU/VLM models, or external services are needed. The optional `tesseract` binary (with the `eng` language data) lets the index builder read scanned pages; install it with `sudo apt install tesseract-ocr tesseract-ocr-eng`, or unpack the `.deb` packages into `~/.local` when there is no root access.

## Design Principles

- **Three distinct artifacts share the "references" name — do not confuse them.** `references.bib` (repository root) is the BibTeX database of citekeys; `references/` is the directory of PDF files; `references/.ground-index/index.sqlite` is the BM25 index built over that PDF directory. A citekey's `file =` field in `references.bib` is the join key from a citation to a PDF in `references/`.
- **Claims are never pre-indexed on the book side.** Only `references/` (ground truth) gets a persistent index. Claims in the chapter/paragraph under review are identified live, by reading the full unit under review and turning each discrete assertion into a short, term-dense query — favor specific technical noun phrases likely to appear verbatim in a source (`"circular convolution"`, `"capacity bound"`), not full conversational sentences.
- **Page text/snippets are candidate pointers, not evidence.** `ground_check.py` locates candidate pages; the reviewer must inspect the actual page (via `--render-page` image inspection or full page text) before asserting any verdict.

## Execution Procedure

### Step 0: Sync references.bib with references/ (download missing PDFs, then refresh the index)
Run this first whenever `references.bib` may have gained entries, or when the user asks to fetch references or update the ground-truth database:
```bash
.venv/bin/python .github/skills/ground-truth-review/scripts/fetch_references.py
```
The script uses paths relative to the project root and does the following:
1. Checks that `references.bib` exists. If it does not, it says so and stops (there is nothing to download and the index is left as it is).
2. Lists the entries whose `file =` field is empty or names a PDF that is not in `references/`.
3. Tries **open, legitimate sources only** for each of them: a `pdf_url` field, a `url` field that points to a PDF, arXiv, ACL Anthology, Unpaywall (set `UNPAYWALL_EMAIL` to enable it) and OpenAlex (by DOI, then by title). It never uses shadow libraries (Sci-Hub, Anna's Archive and similar); do not add them.
4. Keeps a download only if it is a readable PDF whose first pages contain most words of the title (scans, which have no text to check, are accepted only from sources tied to the work by an identifier or by `pdf_url`). The file is saved as `references/YYYY_surname_firstwords.pdf` and its name is written in the entry's `file =` field.
5. Runs the index builder (adds the new PDFs, prunes removed ones). Pass `--no-index` to skip this.

Options: `--dry-run` only lists what is missing, `--only <citekey> ...` restricts the run, `--bib` and `--references-dir` override the default locations. Entries that could not be found are listed at the end: ask the user for the PDF, or for a legal direct link that you can store in a `pdf_url` field (BibTeX ignores unknown fields), and run the script again. A reference without a PDF is reported as **unverifiable locally** (Step 5), not as an error of the draft.

### Step 1: Index Check / Build
Verify that `references/.ground-index/index.sqlite` exists and is up to date. If the database file is missing or if `references/` has changed (PDFs added or removed):
- Step 0 already refreshes the index. To rebuild it on its own, run the fast PyMuPDF index builder (indexes the full corpus in ~5 seconds):
  ```bash
  .venv/bin/python .github/skills/ground-truth-review/scripts/build_index.py
  ```
- **Scanned and unreadable pages are OCRed automatically.** A page with no text layer (a scan), or whose text layer is unreadable (a broken font encoding shows up as mostly control characters), is rendered at 300 DPI and read with Tesseract, in parallel across pages. The PDF itself is never modified. The recognised text is stored in the index with `source = "tesseract"` (visible in `ground_check.py` hits and in the builder's `sources` summary), and the builder warns how many pages were OCRed. OCR text is noisy, especially on mathematics, so treat such hits as pointers and confirm them with `--render-page` (Step 4). Without `tesseract` on `PATH` the pages are indexed as empty and the builder says so; install it and re-run `build_index.py --force <pdf>` to fill them in. Options: `--no-ocr` skips OCR, `--ocr-lang eng+fra` selects other languages (their `.traineddata` must be installed). A PDF indexed before `tesseract` was available is not re-read unless forced: `build_index.py --force "references/<file>.pdf"`.
- This builder both **adds** newly-present PDFs (skipping already-indexed ones unless `--force`) and **prunes** any indexed document whose source PDF is no longer in `references/` (pass `--no-prune` to skip the prune step, or `--dry-run` to preview adds/prunes with no DB changes — pruned-but-not-yet-removed entries are reported with status `would_prune`).

### Step 1.5: Citation-Scoped Retrieval (when the claim carries a citation)
If the claim under review carries a citation (`[@citekey]` or `[@citekey, p. N]`), resolve the citekey in `references.bib` **first**, rather than searching the whole corpus:
- Look up the citekey's `file =` field.
  - If it names a PDF under `references/`, pass `--doc <doc_stem>` to `ground_check.py` to restrict the search to that single document — this is a precision win over a corpus-wide search and is the main practical payoff of having `file =` fields.
  - If `file =` is empty, there is no local copy: skip candidate retrieval, verify only the bibliographic metadata (authors, title, year, venue), and report the claim as **unverifiable locally** (see Step 5) rather than unsupported.
- If the claim carries a page locator (`[@key, p. N]`), prefer `--render-page <doc_stem> <N>` directly over a blind search — the locator already tells you where to look. Only books carry page locators in the text; for a paper the `--doc` restriction is the targeting, and a page found by the search may be reported without being added to the citation.

### Step 2: Live Claim Extraction & Query Formulation
For each discrete assertion in the text under review, classify its claim type and construct a concise, term-dense query (typically 2–4 key terms). Formulate queries tailored to how that claim type appears in literature across the 5 claim archetypes:

1. **Theoretical / Mathematical** (theorems, bounds, algebraic properties, asymptotic complexity, formal definitions):
   - Use named theorems, concept descriptions, invariant names, or key variable terms rather than raw LaTeX equations.
   - *Examples*: `"circular convolution" capacity bound`, `"tensor product representation" unbinding`, `"bias-variance decomposition"`.
2. **Empirical / Experimental / Benchmark** (reported metrics, baseline comparisons, dataset performance, ablations, scaling laws):
   - Use dataset/benchmark name + metric + model or condition.
   - *Examples*: `"GLUE" benchmark score`, `"ImageNet" top-1 accuracy`, `"BLEU" baseline comparison`.
3. **Attribution / Historical / Priority** (who introduced an idea/algorithm/framework, priority of discovery, naming origins):
   - Use author surname + seminal concept name + optional year/milestone.
   - *Examples*: `"Smolensky" "tensor product representation"`, `"Plate" "holographic reduced"`, `"Kanerva" "hyperdimensional"`.
4. **Architectural / Algorithmic / Implementation** (layer dimensions, binding/unbinding operations, activation functions, loss formulations, cleanup memory mechanisms):
   - Use specific component/operation names + mechanistic descriptors.
   - *Examples*: `"cleanup memory" associative`, `"Fourier transform" circular convolution`, `"Hadamard product" binding`.
5. **Taxonomic / Conceptual / Survey** (classification frameworks, paradigm comparisons, qualitative trade-offs):
   - Use taxonomy category name + classification dimensions.
   - *Examples*: `"neurosymbolic" taxonomy integration`, `"vector symbolic" binding properties`, `"representation" continuous symbolic`.

### Step 3: Candidate Retrieval (CLI & Python API)

**CLI Search**:
Run `ground_check.py` with the formulated query:
```bash
.venv/bin/python .github/skills/ground-truth-review/scripts/ground_check.py "<query>" [--top-k 5] [--doc <doc_stem>] [--floor <score>]
```
- `--top-k <N>`: Maximum number of ranked candidate hits to return (default: 5).
- `--doc <doc_stem>`: Filter search strictly to a specific document (e.g. `--doc 1990_tpr_seminal_paper`).
- `--floor <score>`: Score cutoff threshold (default: 0.0).
- **Synonym / Rewording Retry**: If `hits` is empty or returns `no_match`, retry with a reworded query (synonyms, alternate technical terms, broader/narrower phrases) before concluding absence. BM25 is lexical, so a single phrasing can miss a claim present under alternative terminology (e.g. "binding operator" vs "Hadamard product", "capacity bound" vs "crosstalk noise").

**Direct Python API** (for programmatic execution):
```python
from pathlib import Path
from scripts.ground_check import search_index

db_path = Path("references/.ground-index/index.sqlite")
res = search_index(db_path, query='"circular convolution" capacity bound', top_k=5)
for hit in res["hits"]:
    print(f"Doc: {hit['doc']}, Page: {hit['page_no']}, Section: {hit['section']}, Score: {hit['score']}")
```

### Step 3.5: Wikipedia fallback (negative and open-problem claims)
Some claims no paper in `references/` can support: "nobody knows whether...", "remains unproven", "no counterexample is known", "verified up to N", "undecidable". For these, and for any claim for which `references/` returns no hit, `ground_check.py` adds a `wikipedia` block to its JSON (matched fragments and the opening of the best three English Wikipedia articles, with URLs). It is on by default and needs the network:
- It is triggered when BM25 returns no hit, or when the claim contains an open-problem cue (`unsolved`, `nobody knows`, `unproven`, `conjecture`, `no counterexample`...). `--wikipedia` forces it, `--no-wikipedia` keeps the run offline, and a search restricted with `--doc` never uses it.
- Wikipedia is **secondary, good enough evidence for the status of a well-known open problem and for the best known bound** (for example "verified up to 4×10^18 as of 2013" for Goldbach). Quote the number and the year of the article, and name the article in the report. **No citation is added to the book** for such claims, and the book text dates the number ("as of 2013").
- It never replaces a primary source for a theorem, a result, a quote or an attribution. If the claim is cited, resolve the citekey first (Step 1.5). Report a Wikipedia-only verdict as *Supported (secondary: Wikipedia, article, date)* or *Contradicted (secondary)*, never as a `blocker` by itself, and check the article's own references when the number is load-bearing.
- Measured on `eval/gold_open_claims.jsonl` (see `eval/eval_open_claims.py`): the corpus alone settles almost none of these claims, the fallback settles most of them (numbers in `eval/EVAL_REPORT.md`).

### Step 4: Page Evidence Verification (Render Page to PNG)
Inspect the actual page content of candidate hits before asserting any verdict. Do not rely solely on snippet text:
- Render and view the high-resolution (150 DPI) page image:
  ```bash
  .venv/bin/python .github/skills/ground-truth-review/scripts/ground_check.py --render-page <doc_stem> <page_no>
  ```
  *(Saves rendered PNG to `references/.ground-index/renders/<doc_stem>_p<page_no>.png` for exact visual validation of formulas, proof details, tables, or diagrams.)*
- Alternatively, call `render_page_image(doc, page_no)` from Python.

### Step 5: Emit Findings & Severity Mapping
Map verified evidence into findings according to four verdict categories:

- **Supported** `(doc, page, section)`:
  - The claim is verified against the ground truth reference.
  - No error reported (optionally noted in the review summary as verified).
- **Contradicted** `(doc, page, what differs)`:
  - The source contradicts the claim in the draft (e.g. wrong bound, inverted relationship, misattributed discovery, inaccurate metric).
  - Recommended severity: **`blocker`**.
  - State the file and line, the exact claim in the draft, citation `(doc, page)`, what the source states, and the required correction.
- **Not found / ungrounded** (after synonym/analogy retries, and after the Wikipedia fallback of Step 3.5 for negative and open-problem claims):
  - No reference in `references/` supports the assertion after thorough query reformulation and synonym searches.
  - Recommended severity: **`blocker`**.
  - State the file and line, the ungrounded assertion, report the nearest below-floor candidate (if any) or note that no matching reference exists, and require the author to supply a valid citation or revise the claim.
- **Unverifiable locally**:
  - The claim's citekey resolves in `references.bib`, but its `file =` field is empty — no local PDF copy is held, so there is nothing in `references/` to search or render.
  - This is **distinct from both Contradicted and Not found/ungrounded**: it is not an error in the draft, only a gap in the local corpus. Report it as a note (not a `blocker`), stating that the claim could only be checked against bibliographic metadata and recommending a local copy be added if the claim is load-bearing.

### Step 6: Multi-step Arguments
For multi-step mathematical derivations, algorithmic proofs, or conceptual chains:
- Verify each discrete step and assertion independently.
- Check for subtle term redefinitions, domain shifts, or dropped assumptions partway through the derivation.
