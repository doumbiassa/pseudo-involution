# Documentation index

A guided tour of the curated documentation in this repository,
ordered from most accessible to most technical.

**If you are Davenport — start with
[for_davenport.md](for_davenport.md), a one-document layout of
every novel contribution this project produced, organised for
paper review.**

## For a mathematician who does not code

- **[Five new number sequences from this project — explained from
  basic algebra](five_new_sequences_explained.md)** — a self-contained
  walkthrough of the five new integer sequences discovered by the
  pipeline. No power-series prerequisites; just high-school algebra.
  Includes the closed-form formulas, a hand-verifiable proof that
  each sequence comes from a pseudo-involution, and instructions for
  submitting any new family member to OEIS.

## For a Riordan-group researcher

- **[Headline finding: an infinite parametric family of
  pseudo-involutions](closed_form_search.md)** — full statement of
  the family theorem with a two-line proof, the seven discovered
  family members and the parameter bijection that produces them,
  predicted closed forms for new family members not yet in the
  search corpus, and the characterisation result (exp_026 + exp_027)
  that the family is unique to the $b_2 = b_4 = 0$ corner with binary
  $c$-parameters.

- **[exp_023 — the 25 parametric one-parameter families](auto_theorems_phase1.md)** —
  for each cluster of 3+ discoveries that vary in a single parameter
  axis, the truncated symbolic family $(g(a, z), f(a, z))$ produced
  by the recursion with the varying coordinate left as a free
  indeterminate $a$, plus computer-verified pseudo-involution
  identities mod $z^{11}$ in $\mathbb{Q}[a]$.

- **[exp_026 — closed-form search on the weak f != z corner](f_neq_z_search_report.md)** —
  the 29 discoveries with $b_2 = 0$ but $b_4 \neq 0$ (or non-binary
  $c$) admit zero closed forms even at search budget
  $(G_{\deg}, z_{\deg}) \leq (4, 7)$. Half of the negative-result
  characterisation.

- **[exp_027 — closed-form search on the strong f != z corner](f_neq_z_strong_report.md)** —
  the 84 discoveries with $b_2 \neq 0$. Limited search budget (recursion
  cost), but still zero closed forms at $(G_{\deg}, z_{\deg}) \leq (3, 3)$.
  Together with exp_026, completes the characterisation: 113/113 f != z
  cases admit no low-degree algebraic closed form.

## For a developer or reproducer

- **[../README.md](../README.md)** — quick start, install
  instructions, project layout, test-suite invocation, link to the
  Davenport PR.
- **[../streamlit_app/README.md](../streamlit_app/README.md)** —
  how to run the browser UI locally **and how to deploy it to
  Streamlit Cloud at a public URL**.
- **[../experiments/](../experiments/)** — every experiment driver
  ships with a `run.py` plus a `run.log` of the most recent
  invocation. To reproduce a result, run the corresponding `run.py`.
- **[auto_research.md](auto_research.md)** — how to start the
  autonomous research runner, how the adaptive sampler works, and
  how the Streamlit "Auto Research" page tails its log.

## For the new mathematical findings (this session)

- **[long_columns_and_nonneg_analysis.md](long_columns_and_nonneg_analysis.md)** —
  100-term leftmost columns for every nonempty subset $S \subset
  \{1, 3, 5, 7, 9, 11, 13\}$, plus the proved theorem that **no
  dense subset gives an all-non-negative column** — the
  sign-alternation of $\sqrt{1 + u}$'s binomial expansion makes
  this unavoidable.

- **[b_sequence_integer_locus.md](b_sequence_integer_locus.md)** —
  Empirical characterisation of *which* $(b_2, b_4, c_1, c_3, c_5)$
  tuples produce all-integer pseudo-involutions. Two clean findings:
  every integer $(b_2, b_4)$ produces an integer $\Phi$ (Finding 1);
  every "all-even" tuple in $\{-2, 0, 2\}^5$ (extended to $\pm 4$
  in a spot-check) produces an integer-coefficient pseudo-involution
  (Finding 2). The latter extends the headline infinite-family
  theorem from one corner $(b_2 = b_4 = 0)$ to 9 + corners — every
  even-$(b_2, b_4)$.

## For paper-writing

- **[../manuscripts/handoff_for_davenport.tex](../manuscripts/handoff_for_davenport.tex)** —
  the version of the paper handoff with the Eq.(10) and
  Prop 4.3 corrections, plus the closed-form section for the 9
  OEIS-matched discoveries. (Does not yet include the
  infinite-family theorem — that's a follow-up.)
- **[../manuscripts/corrections_for_davenport.tex](../manuscripts/corrections_for_davenport.tex)** —
  long-form companion document with the full eight-step Taylor
  derivation behind the Eq.(10) correction.
- **[../manuscripts/ml_methodology_paper.tex](../manuscripts/ml_methodology_paper.tex)** —
  workshop-format paper on the ML methodology.
