# pseudo-involutions-ml

Machine-learning-driven discovery of pseudo-involutions in the Riordan group, with along-the-way corrections and extensions to Davenport, Dixon, Doumbia (2026), *Constructing Pseudo-Involutions in the Riordan Group: Theory, Examples, and Computational Discovery*.

## What this project does

Riordan arrays are infinite triangular matrices defined by two power series `g` and `f`. A *pseudo-involution* is a special pair `(g, f)` satisfying

- `Φ(Φ(z)) = z`, where `Φ(z) = f(-z)`, and
- `g(z) · g(-f(z)) = 1`.

For each pseudo-involutory `f`, an *infinite-dimensional* family of `g`'s share that `f` (one free parameter per odd index — see Math Finding #2 below). This project samples that joint search space, verifies each candidate symbolically, and validates discoveries against the OEIS.

## Math findings (along-the-way corrections to the source paper)

Two errors in the Davenport–Dixon–Doumbia (2026) paper were uncovered while building the search infrastructure. Both are independently verified by symbolic and numerical methods in `notebooks/verify_paper_eq10.py` and `notebooks/verify_prop_4_3.py`.

**Finding #1 — Equation (10) sign + coefficient error.** The paper states `b_5 = -3 b_2 b_4 - b_2^4`. The correct formula is

```
b_5 = 2 b_2^4 - 3 b_2 b_4
```

With `b_2 = b_4 = 1` (Example 5.6's input) the paper claims `b_5 = -4`; that value leaves `[z^5] Φ(Φ(z)) = 6 ≠ 0`. The correct value `b_5 = -1` makes `Φ(Φ(z)) = z` exactly through order 15.

A new analogous formula at the next order, derived by the same method:
```
b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 - 2 b_4^2
```

**Finding #2 — Proposition 4.3 overclaims uniqueness.** The proposition states the `[z^n]` equation has `c_n` with leading coefficient 2 for every `n`. In fact, by direct expansion, the coefficient on `c_n` at degree `n` is exactly `1 + (-1)^n`:

```
n even:  coefficient = 2     (c_n uniquely determined)
n odd:   coefficient = 0     (c_n is FREE; the equation becomes a constraint)
```

For pseudo-involutory `f` the odd-`n` consistency constraint is automatically satisfied. So pseudo-involutions sharing a fixed `f` form an *infinite-dimensional* family, with one free parameter per odd `n`. Proposition 5.2 in the same paper, `((1−az)^r, z/(1−az))`, is one one-parameter slice of that larger family. The codebase exhibits five distinct pseudo-involutions all sharing `f = z/(1−z)`, three of which are not in the `(1−z)^r` family.

## Project structure

```
psinv/
  oracle/          symbolic verification (Theorem 3.2)
  representation/  free-parameter recursion (Theorem 4.1, with Eq.10 fix)
                   g-recovery via h-parameterisation and c-parameterisation
  search/          grid sweep + OEIS lookup (with prefix-match filter)
  model/           (Phase 2 — learned proposers)
  analysis/        (reports)
data/
  known_families.json     benchmark of known pseudo-involutions
  oeis_cache/             cached OEIS responses
  discoveries/            verified candidate pairs
notebooks/
  verify_paper_eq10.py    four-method verification of Finding #1
  verify_prop_4_3.py      four-method verification of Finding #2
experiments/
  exp_001_baseline_grid/      h-parameterised grid (small)
  exp_002_oeis_lookup/        OEIS validation of exp_001 (substring matches)
  exp_003_c_param_grid/       c-parameterised grid (wider)
  exp_004_oeis_validation_v2/ OEIS prefix-match validation of exp_003
tests/                      33 pytest tests, all passing
```

## Phases

| Phase | What                                                            | Status      |
|-------|-----------------------------------------------------------------|-------------|
| 0     | Symbolic oracle + benchmark + corrected Theorem 4.1 recursion   | done        |
| 1     | g-recovery (h and c modes); end-to-end pipeline; baseline grid  | done        |
| 1.5   | OEIS validation infrastructure with prefix-match filter         | done        |
| 1.6   | Wider grid using c-parameterisation                              | done        |
| 1.7   | OEIS validation of wider grid; identify novel sequences          | done        |
| 2     | Learned proposer (VAE / transformer)                             | not started |
| 3     | Closed discovery loop (propose → verify → score → retrain)       | not started |
| 4     | Writeup (math findings + ML methodology)                         | drafting    |

## Reproducing the results

```bash
# Set up
/opt/anaconda3/bin/python3.13 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Verify the math findings
python notebooks/verify_paper_eq10.py
python notebooks/verify_prop_4_3.py

# Run the test suite (33 tests)
pytest -v

# Re-run the experiments (each ~10-20 min)
python experiments/exp_001_baseline_grid/run.py
python experiments/exp_002_oeis_lookup/run.py
python experiments/exp_003_c_param_grid/run.py
python experiments/exp_004_oeis_validation_v2/run.py
```

## Source papers

- Davenport, Dixon, Doumbia (2026). *Constructing Pseudo-Involutions in the Riordan Group: Theory, Examples, and Computational Discovery.*
- Davenport, Frankson, Shapiro, Woodson (2024). *An Invitation to the Riordan Group.* ECA 4:3.
- Burstein, Shapiro (2022). *Pseudo-Involutions in the Riordan Group.* J. Integer Sequences 25, Article 22.3.6.
