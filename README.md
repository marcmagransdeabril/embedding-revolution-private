# The Embedding Revolution

### *Navigating High-Dimensional Knowledge Manifolds Through the Geek's Lens*

**Author: Marc Magrans de Abril**

---

## 📖 Overview

We are living through what public discourse calls the "Generative AI Revolution." But beneath the buzzwords, transformer attention heads, and probabilistic text generators lies a much deeper, quieter mathematical paradigm shift: **the Embedding Revolution**.

For centuries, human engineering and scientific modeling relied on explicit symbolic equations, discrete databases, and low-dimensional coordinate systems. Modern AI has upended this by discovering that almost any complex facet of reality—human language, protein folding, robotic trajectories, graph topologies, and logical reasoning—can be mapped onto continuous, high-dimensional geometric manifolds. Once embedded, knowledge is no longer static text or discrete tables; it becomes a geometry in which semantics are vectors, analogies are parallel transport, relations are algebraic operations, and reasoning is a path through latent space, one draw from a distribution of paths rather than a guaranteed route to the answer.

Written in the personal, candid, and intellectually curious spirit of *Through the Geek's Lens*—but with a sharper technical edge for engineers, computer scientists, mathematicians, and physicists—this book explores how high-dimensional embedding spaces work, how they are generated, how they tame the bizarre geometry of high dimensions, and how they bridge classical computer science, deep learning, quantum logic, topological data analysis, and neurosymbolic architectures.

### Read the book

- [EPUB](_book/The-Embedding-Revolution.epub)
- [PDF](_book/The-Embedding-Revolution.pdf)

---

## 📚 Book Architecture & Single Source of Truth

The prologue, acknowledgments, disclaimers, mathematical conventions, and the book's roadmap (one paragraph per chapter, with its scale test and its hand-off to the next) are maintained in **[index.qmd](index.qmd)**. The section-level outline of each chapter lives in its own file under `chapters/`, which is a stub until the chapter is written.

The book is an exploration, so the roadmap is a plan and not a thesis. Each chapter is tagged `definitive`, `provisional` or `idea` (front matter `status:`, mirrored in the roadmap; sections can carry `{.provisional}` or `{.idea}`), and `make status` lists them. Ideas stay in the book until they are dropped; dropped ideas, with the reason, go to `notes/ideas.qmd`, which is not part of the book. Durability metrics are tracked in `notes/durability.json` (`make durability`). The `review-doc` skill checks all of this (§17, §18).

---

## 🛠️ Environment Setup & Build Automation

This project uses Quarto and a Python virtual environment (`.venv`) for rendering book formats, executing code blocks, and running validations.

### Activate Virtual Environment

```bash
source .venv/bin/activate
```

Or run commands directly via the virtual environment:

```bash
.venv/bin/python <script.py>
.venv/bin/pytest
```

### Building the Book

The repository includes a comprehensive `Makefile` supporting publication outputs:

```bash
# Build HTML and PDF book (O'Reilly 7in x 9.1875in format)
make book

# Build PDF book
make pdf

# Build interactive HTML book
make html

# Build EPUB 3 ebook
make epub

# Validate chapter markdown, math, and cross-references
make validate
```

