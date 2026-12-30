# Idea for later: KL divergence between Gaussians as a measure of inclusion

Status: copied from `chapters/origin_of_interior.qmd` (the chapter has not been changed yet). To be removed from the chapter when the Gaussian section moves to probabilistic boxes (Dasgupta et al. 2020). Kept here because KL is likely to be needed later in the book.

Files kept with this note, in `notes/kl_gaussian_idea/` (copies; the originals are still in `code/origin_of_interior/` and `figures/origin_of_interior/` until the chapter is rewritten, and can then be deleted there):
- `gaussian_examples.png` and `gaussian_examples.py`: the four constructed cases (self-contained; running it rewrites the PNG in that folder).
- `gaussian_softmax.py`: hinge against softmax comparison of Word2Gauss losses. It imports `gaussian_world_large` and `utils` from `code/origin_of_interior/`, so run it from there.
- `tmp/findings.md`: experiments and the literature check.

![Four constructed pairs of two-dimensional Gaussians, one per row. Left: word W (orange) and context C (blue), with the vectors of the means. Middle and right: integrand of KL(W||C) and of KL(C||W), symmetric log scale.](kl_gaussian_idea/gaussian_examples.png)

What the material establishes (see `tmp/findings.md`):
- Order $D_{\mathrm{KL}}(\mathcal{N}_w\,\|\,\mathcal{N}'_c)$: the word is the data and the context is the model, the same direction as the NNLM cross-entropy. Word2Gauss uses the opposite order.
- A low divergence in one direction does not establish inclusion. Cases A and B of the figure, one inside and one outside, have divergences of the same order. The asymmetry comes from the difference in widths.
- The overlap (dot product) tells whether two words are related. KL adds a direction only for related pairs. This two-step reading is ours and is not in the Word2Gauss paper.

Text as it stood in the chapter (figure `@fig-origin-kl-examples`, file `gaussian_examples.png` above):

---

An alternative approach to understand the direction of the inclusion for a pair of words is to use the Kullback–Leibler divergence of the word from the context, which is inherently asymmetric and can capture the notion of inclusion more naturally:

$$
\begin{aligned}
D_{\mathrm{KL}}(\mathcal{N}_w \,\|\, \mathcal{N}'_c)
&= \int_{\mathbb{R}^d} \mathcal{N}(\mathbf{x}; \boldsymbol{\mu}_w, \boldsymbol{\Sigma}_w) \,\log \frac{\mathcal{N}(\mathbf{x}; \boldsymbol{\mu}_w, \boldsymbol{\Sigma}_w)}{\mathcal{N}(\mathbf{x}; \boldsymbol{\mu}'_c, \boldsymbol{\Sigma}'_c)} \, d\mathbf{x} \\
&= \frac{1}{2} \sum_{k=1}^{d} \left[ \frac{\sigma_{wk}^2}{\sigma'^2_{ck}} + \frac{(\mu'_{ck} - \mu_{wk})^2}{\sigma'^2_{ck}} - 1 + \log \frac{\sigma'^2_{ck}}{\sigma_{wk}^2} \right],
\end{aligned}
$$

To read the integral, draw a point $\mathbf{x}$ from the word Gaussian $\mathcal{N}_w$ and look at the ratio of the two densities at that point. If the context Gaussian $\mathcal{N}'_c$ gives $\mathbf{x}$ about as much density as the word does, the ratio is close to 1 and its logarithm close to 0. If the context gives it much less density, the logarithm is large. The divergence is the average of this log ratio over the points drawn from the word, so it is $0$ when the two Gaussians are the same and grows as the word puts mass where the context has almost none. It is the cross-entropy of the context as a model of the word, $-\mathbb{E}_{\mathbf{x}\sim\mathcal{N}_w}[\log \mathcal{N}'_c(\mathbf{x})]$, minus the entropy of the word, $H(\mathcal{N}_w)$, which does not depend on the context. As with the loss of the NNLM, a low divergence means that the context is a good predictive model of the word, and correspondingly, a high divergence means that the context is a poor predictive model of the word.

In order to build an intuition of the divergence, @fig-origin-kl-examples shows four constructed pairs of Gaussians in an embedding space with $d=2$. 

*Subplot A, a narrow word inside a wide context.* Every point drawn from the word falls where the context has density, so $D_{\mathrm{KL}}(\mathcal{N}_w \,\|\, \mathcal{N}'_c)$ is low (3.32). In the other direction most points drawn from the wide context fall in the tails of the narrow word, and the divergence is high (68.84). This is the pattern that we expect from inclusion: the context covers the word and not the reverse. The cosine distance is 0.00, because both means point in the same direction, so it cannot tell which Gaussian is wider.

*Subplot B, a narrow word outside a wide context.* The word is slightly wider than in A, the context is about half as wide, and the word has moved out of it. The divergence of the word from the context rises to 4.49, and the reverse is 54.73. Both divergences are of the same order as in A (4.49 against 3.32, and 54.73 against 68.84), although the word is no longer inside the context. The pair of values therefore cannot tell us that the word lies inside the context, and the asymmetry comes from the difference in widths. The only difference is that the smaller divergence is a little higher, and without a reference such as C (0.40) we would not know how much that gap means. The cosine distance is 0.08, almost that of A, so it barely registers that the word left the context. Note that this case has divergences similar to the subplot A, but without an inclusion relation.

*Subplot C, similar Gaussians, close.* With equal widths the two divergences are equal and low (0.40). Neither Gaussian covers the other, and the words are interchangeable. This is the case of two words of the same level, like `king` and `queen`, whose contexts coincide.

*Subplot D, similar Gaussians, far apart.* The divergences are again equal, and now high (14.50). The Gaussians put their mass in different places, so each is a poor model of the other. The cosine distance (0.57) also grows here.

Read together, the divergences tell us the following. Two equal and low values mean the same inclusion/hierarchical level and relatedness. Two equal and high values mean unrelated. Two unequal values mean different widths. A large asymmetry does not say whether the narrower Gaussian lies inside the wider one, since A and B, one inside and one outside, have divergences of the same order (3.32 and 4.49, 68.84 and 54.73). The divergences alone therefore do not tell us that two words are related or that one includes the other. In order to know if they are related we should measure the cosine distance which in this case is the integral of the two distributions.


![Four constructed pairs of two-dimensional Gaussians, each row is one pair of word $W$ (orange) and context $C$ (blue). Left: the Gaussian distribution of the word and context as circles of two standard deviations, with the vectors of their means from the origin and the cosine distance (one minus the cosine) between the means. Middle and right: the integrand $p(x)\log\big(p(x)/q(x)\big)$ of $D_{\mathrm{KL}}(\mathcal{N}_w \,\|\, \mathcal{N}'_c)$ and of the reverse divergence, whose integral is the number in the title. Red marks where the divergence accumulates, and blue where the second density is higher than the first.](../figures/origin_of_interior/gaussian_examples.png){#fig-origin-kl-examples width=100%}

But once we have a way to measure the relatedness and the inclusion direction between words using the divergences and the cosine distance, the question is how to automatically capture the parameters of these Gaussina densities from a text corups.
