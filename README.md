---
title: Pseudo-Involution Discovery
emoji: ∮
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.45.1
app_file: streamlit_app/app.py
pinned: false
short_description: Riordan pseudo-involution discovery + closed-form search
---

# pseudo-involution-discovery

Machine-learning-driven discovery of integer-coefficient Riordan
pseudo-involutions, with along-the-way corrections and extensions to
Davenport, Dixon, Doumbia (2026), *Constructing Pseudo-Involutions
in the Riordan Group: Theory, Examples, and Computational Discovery*.

## Headline finding

For every finite subset $S \subset \{1, 3, 5, 7, 9, \ldots\}$ of
positive odd integers, the Riordan array $(g_S(z),\ z)$ with

$$g_S(z) = P_S(z) + \sqrt{1 + P_S(z)^2},
  \qquad P_S(z) = 2 \sum_{k \in S} z^k$$

is a pseudo-involution (two-line proof; see
[docs/closed_form_search.md](docs/closed_form_search.md)).

The ML pipeline found seven members of this family bijectively
matching the seven nonempty subsets of $\{1, 3, 5\}$. Five are new
to OEIS; the other two reinterpret OEIS sequences A028928 (theta
series for Gram matrix $[3,1;1,5]$) and A182122 as parametric
specialisations of the new Riordan family.

A complete characterisation experiment (exp_026 + exp_027) confirms
the family is unique to the strict $f = z$ corner with binary
$c$-parameters: **all 113 other discoveries** (with $b_2 \neq 0$ or
$b_4 \neq 0$ or non-binary $c$) admit zero low-degree algebraic
closed forms — exp_026 ruled out 0/29 weak cases at search budget
up to $(G_{\deg}, z_{\deg}) = (4, 7)$, exp_027 ruled out 0/84 strong
cases at $(3, 3)$. Both positive and negative results combine into a
single characterisation theorem.

## Where to start

**See [`docs/INDEX.md`](docs/INDEX.md) for a guided tour of the writeups.** Quick
links by audience:

| If you are a … | Start here |
|---|---|
| Mathematician (non-coder) | [docs/five_new_sequences_explained.md](docs/five_new_sequences_explained.md) — basic-algebra walkthrough of the five new sequences |
| Riordan researcher | [docs/closed_form_search.md](docs/closed_form_search.md) — theorem statement, proof, predictions for new family members |
| Looking for the 100-term data | [docs/long_columns_and_nonneg_analysis.md](docs/long_columns_and_nonneg_analysis.md) — all 127 subsets of $\{1,3,5,7,9,11,13\}$, 101 terms each, plus the non-negativity theorem |
| Want to start the auto-researcher | [docs/auto_research.md](docs/auto_research.md) — `python -m psinv.auto.runner --hours 4` |
| Davenport (PR review) | [https://github.com/drdixon24/Riordan_arrays/pull/1](https://github.com/drdixon24/Riordan_arrays/pull/1) |
| User of the Streamlit app | [streamlit_app/README.md](streamlit_app/README.md) — `streamlit run streamlit_app/app.py` or deploy to Streamlit Cloud |
| Developer / reproducer | "Quick start" section below |

## Math findings carried over from the original paper

Two errors in the Davenport–Dixon–Doumbia (2026) paper were uncovered
while building the search infrastructure. Both are independently
verified by symbolic methods in `notebooks/verify_paper_eq10.py` and
`notebooks/verify_prop_4_3.py`.

**Equation (10) sign + coefficient error.** Paper states
$b_5 = -3 b_2 b_4 - b_2^4$. Correct: $b_5 = 2 b_2^4 - 3 b_2 b_4$.
The same method yields the new identity
$b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 - 2 b_4^2$.

**Proposition 4.3 overclaims uniqueness.** The $[z^n]$ equation has
coefficient on $c_n$ equal to $1 + (-1)^n$ — vanishing for odd $n$.
So pseudo-involutions sharing a fixed $f$ form an
*infinite-dimensional* family, with one free parameter per odd $n$.

## Project layout

```
.
├── README.md                          # this file
├── docs/                              # human-readable writeups
│   ├── five_new_sequences_explained.md  # basic-algebra-level
│   ├── closed_form_search.md            # full theorem + characterisation
│   ├── auto_theorems_phase1.md          # 25 parametric families
│   └── (more index entries below)
├── psinv/                             # python package
│   ├── oracle/                          # symbolic verification
│   ├── representation/                  # Theorem 4.1 recursion (Eq.10 fix)
│   ├── search/                          # OEIS lookup + grid sweep
│   ├── closed_form/                     # algebraic-equation search + ML loop
│   ├── theorems/                        # parametric-family theorem builder
│   ├── model/                           # GBM-based filter + ensemble
│   └── analysis/                        # reports
├── streamlit_app/                     # browser UI for non-coders
├── experiments/                       # reproducible drivers
│   ├── exp_001..exp_021                 # earlier phases (grid + OEIS)
│   ├── exp_023_theorem_phase1/          # parametric-family builder
│   ├── exp_024_theorem_phase2/          # closed-form on families
│   ├── exp_025_closed_form_search/      # the f=z hits
│   └── exp_026_f_neq_z_search/          # negative result on f!=z
├── tests/                             # pytest (46+ tests, all green)
├── data/discoveries/                  # JSON outputs (gitignored)
├── manuscripts/                       # LaTeX paper drafts
└── notebooks/                         # paper-correction notebooks
```

## Quick start

### Browser UI

```bash
pip install -e ".[ui]"
streamlit run streamlit_app/app.py    # http://localhost:8501
```

Five pages: Home, Discoveries, Families, Verifier (paste a candidate
$(g, f)$ and get instant oracle verification), LaTeX export, Closed-form
search.

### Run the full discovery pipeline

```bash
pip install -e ".[ml,ui,dev]"
pytest                                 # 46 tests
python experiments/exp_023_theorem_phase1/run.py     # ~8 min
python experiments/exp_025_closed_form_search/run.py # ~27 min
```

### Verify the paper corrections

```bash
python notebooks/verify_paper_eq10.py
python notebooks/verify_prop_4_3.py
```

## Source papers

- Davenport, Dixon, Doumbia (2026). *Constructing Pseudo-Involutions in the Riordan Group: Theory, Examples, and Computational Discovery.*
- Davenport, Frankson, Shapiro, Woodson (2024). *An Invitation to the Riordan Group.* ECA 4:3.
- Burstein, Shapiro (2022). *Pseudo-Involutions in the Riordan Group.* J. Integer Sequences 25, Article 22.3.6.
