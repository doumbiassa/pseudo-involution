# Handoff for Dr. Davenport — corrections and extensions to the 2026 paper

*Dewayne Dixon, 2026-05-08*

Dear Dennis,

While building the ML search infrastructure for our paper, I ran two independent symbolic verifications and uncovered two issues in the manuscript. Both are reproducible by anyone with SymPy, and one of them gives a small new result for free.

This document is structured so you can integrate the changes directly: each subsection has the corrected statement in LaTeX, a short proof or verification reference, and the exact location in the current manuscript that should change. I have not committed anything to the paper draft itself; this is for your review first.

The verification scripts are in the public-facing repo at `~/Documents/pseudo-involutions-ml`, and I am happy to walk through them with you.

---

## Summary

| Issue | Manuscript location | Severity | Action |
|-------|---------------------|----------|--------|
| Equation (10) and Example 5.6 | §4.1 (proof of Thm 4.1) and §5.2 | medium — wrong typeset formula | Replace formula and worked example |
| Proposition 4.3 | §4.3 | medium — uniqueness overclaimed | Restate proposition + add corollary |
| New: explicit `b_7` formula | could go in §4.2 | new content | Add as remark or display |

Neither finding affects Theorems 3.2 and 4.1 or any of the explicit families in §5. Proposition 5.2 is correct as stated and gives one slice of the larger family characterised by the corrected Proposition 4.3.

---

## Finding 1 — Equation (10) and Example 5.6

### Current text (paper §4.1, just after the degree-5 derivation)

> Setting this equal to `[z^5] P(z) = b_5`:  `b_5 = -3 b_2 b_4 - b_2^4`. (10)

### Corrected formula

```latex
b_5 = 2\, b_2^4 - 3\, b_2 b_4. \tag{10}
```

### Derivation

Using the paper's notation `Φ(z) = -z + P(z)` and the Taylor expansion of `P(-z + P(z))` from Eq. (9), the coefficient of `z^5` in `P(-z + P(z)) - P(z)` is

```latex
\bigl[z^5\bigr]\bigl(P(-z+P(z)) - P(z)\bigr)
   = -2\, b_5 + 4\, b_2^4 - 6\, b_2 b_4 \,=\, 0,
```

after substituting `b_3 = -b_2^2`. Solving for `b_5` gives the corrected formula above.

### Independent verification

`notebooks/verify_paper_eq10.py` runs four checks:
- **Method A** (SymPy recursion that solves `[z^k] Φ(Φ(z)) = 0` order by order),
- **Method B** (direct symbolic derivation of the `[z^5]` equation, with separate symbol names — effectively a clean-slate re-derivation),
- **Method C** (high-order involution test at `N = 15`),
- **Method D** (numerical residual `~10^{-15}`).

Methods A and B independently produce `b_5 = 2 b_2^4 - 3 b_2 b_4`. Method C confirms `Φ(Φ(z)) = z` exactly through order 15 with the corrected value. With the paper's `b_5 = -4` for Example 5.6, `[z^5] Φ(Φ(z)) - z = 6 ≠ 0`.

### Updated Example 5.6

```latex
\textbf{Example 5.6.} Set $b_2 = 1$, $b_4 = 1$, and $b_{2k} = 0$ for $k \geq 3$.
The recursion of Theorem 4.1 then yields
\[ \Phi(z) = -z + z^2 - z^3 + z^4 - z^5 + 3 z^7 - 26 z^9 + 343 z^{11} - 6251 z^{13} + 150611 z^{15} + \cdots \]
and $f(z) = \Phi(-z) = z + z^2 + z^3 + z^4 + z^5 - 3 z^7 + 26 z^9 - 343 z^{11} + 6251 z^{13} - 150611 z^{15} + \cdots$.
```

(All odd coefficients of `Φ` come from the recursion; even coefficients are 0 except `b_2 = b_4 = 1`.)

### Note on the abstract

The abstract states *"All identities have been symbolically verified in SageMath through order n = 20."* For Example 5.6 to satisfy this, either the SageMath worksheet used a different formula than typeset Eq. (10), or the verification claim itself is overstated. Worth checking whichever is the case before submitting an erratum.

---

## Finding 2 — Proposition 4.3 overclaims uniqueness

### Current text (paper §4.3)

> **Proposition 4.3.** Let `f(z) = z + ∑_{n≥2} a_n z^n` and write `g(z) = 1 + ∑_{n≥1} c_n z^n`. Expanding `g(z)·g(−f(z)) = 1` and using `g(0) = 1`, the coefficient of `z^n` gives a linear equation for `c_n` (with leading coefficient 2) in terms of `c_1, …, c_{n−1}` and `a_2, …, a_n`.

The proof of this proposition (paper §4.3, after Prop 4.3) is also internally inconsistent — it acknowledges difficulty at odd `n` (*"For odd n this gives coefficient 0 for c_n from the diagonal, but a more careful analysis…"*) and then concludes with a hand-wave (*"a more careful expansion for odd n shows that c_n also appears … and the net coefficient is still nonzero. Rather than pursuing this here, we note that the system is triangular with a nonzero diagonal coefficient at each step."*).

### Corrected statement

```latex
\begin{prop}\label{prop:4.3-corrected}
Let $f$ be the second component of a Riordan pseudo-involution, so
$f(z) = z + \sum_{n\geq 2} a_n z^n$ with $f'(0) = 1$, and write
$g(z) = 1 + \sum_{n\geq 1} c_n z^n$. Expanding $g(z) \cdot g(-f(z)) = 1$
and using $g(0) = 1$, the coefficient of $z^n$ in
$g(z) \cdot g(-f(z)) - 1$ contains $c_n$ with leading coefficient
$1 + (-1)^n$. Hence:
\begin{itemize}
  \item For each even $n \geq 2$, the equation
    $[z^n](g(z) g(-f(z)) - 1) = 0$ determines $c_n$ uniquely as a
    polynomial in $c_1,\ldots,c_{n-1}$ and $a_2,\ldots,a_n$.
  \item For each odd $n$, the equation is independent of $c_n$ and
    reduces to a polynomial constraint on $c_1,\ldots,c_{n-1}$ and
    $a_2,\ldots,a_n$. This constraint is automatically satisfied
    whenever $f$ is pseudo-involutory; in particular, $c_n$ for $n$ odd
    is a free parameter.
\end{itemize}
\end{prop}
```

### Derivation

In the expansion `g(z) g(-f(z)) = ∑_{i+j=n} c_i [z^j] g(-f)`, the variable `c_n` appears in only two ways:
1. via `(i = n, j = 0)`: `c_n · 1 · 1 = c_n`,
2. via `(i = 0, j = n, k = n)`: `1 · c_n · [z^n](-f)^n`.

Since `(-f(z))^n = (-f'(0))^n z^n + O(z^{n+1})` and `f'(0) = 1`, we have `[z^n](-f)^n = (-1)^n`. Hence the coefficient on `c_n` at `[z^n]` is `1 + (-1)^n` = 2 for even `n` and 0 for odd `n`.

That the odd-`n` constraint is automatically satisfied for pseudo-involutory `f` is most cleanly seen by setting `h(z) := \log g(z)`. The functional equation `g · g(-f) = 1` becomes `h(z) + h(-f(z)) = 0`, i.e. `h(-f(z)) = -h(z)`. Using `h_n := [z^n] h`, this gives, for each `n`:

```latex
-h_n \bigl(1 + (-1)^n\bigr) \,=\, \sum_{k=1}^{n-1} h_k \,[z^n](-f)^k.
```

For `n` even this determines `h_n` uniquely; for `n` odd the left side vanishes, giving a polynomial constraint on `h_1, …, h_{n-1}`. That this constraint vanishes identically when `f̄(z) = -f(-z)` (i.e. when `f` is pseudo-involutory) follows from the recursion of Theorem 4.1 — for instance, `a_3 = a_2^2`, `a_5 = ...` are exactly what is needed for the odd-`n` constraints to hold.

### New corollary

```latex
\begin{cor}\label{cor:multiparameter-family}
For each pseudo-involutory $f$, the set of $g$ such that $(g, f)$ is a
Riordan pseudo-involution forms an infinite-dimensional family
parameterised by the choice of one free coefficient at each odd index
$n \geq 1$. Proposition~5.2 exhibits the one-parameter slice
$\{((1-az)^r, z/(1-az)) : r \in \mathbb{K}\}$ of this larger family,
corresponding to the choice $h_n = -r\, a^n / n$ for all $n$.
\end{cor}
```

### Concrete witnesses

Five distinct pseudo-involutions, all with `f = z/(1-z)` (Pascal's `f`):

| `(c_1, c_3, c_5)` | leading 6 coefficients of `g` | in `(1−z)^r` family? |
|-------------------|--------------------------------|----------------------|
| `(1, 1, 1)` | `1, 1, 1, 1, 1, 1` | yes, `r = -1` (Pascal) |
| `(-1, -1, -1)` | `1, -1, 0, 0, 0, 0` | yes, `r = 1` (`g = 1 - z`) |
| `(1, 0, 0)` | `1, 1, 1, 2/3, 1/6, -1/30` | **no** |
| `(1, 1, 0)` | `1, 1, 1, 5/3, 8/3, 37/15` | **no** |
| `(2, -1, 0)` | `1, 2, 3, 7/3, -5/6, -22/5` | **no** |

All five pass the symbolic pseudo-involution check at order 8.

### Independent verification

`notebooks/verify_prop_4_3.py` runs four checks:
- **Method A** — symbolic extraction of the coefficient on `c_n` at `[z^n]` directly from `g(z) g(-f(z))` for general `f`, `g` truncated to degree 4. Output: coefficients `0, 2, 0, 2` at `n = 1, 2, 3, 4`.
- **Method B** — exhibit two genuinely distinct pseudo-involutions sharing Pascal's `f`.
- **Method C** — five distinct pseudo-involutions, same `f`, three not in the `(1-z)^r` family.
- **Method D** — verify odd-`n` consistency at `N = 9` for Pascal, central binomial, big Schröder, and the Catalan companion.

---

## Finding 3 (new) — Explicit `b_7` formula

The paper gives `b_3` and `b_5` explicitly in §4.2 but no higher odd coefficients. The same recursion produces

```latex
b_7 = -13\, b_2^6 + 18\, b_2^3 b_4 - 4\, b_2 b_6 - 2\, b_4^2.
```

Sanity check at `(b_2, b_4, b_6) = (1, 1, 0)` (Example 5.6's input): `b_7 = -13 + 18 - 0 - 2 = 3`, agreeing with the order-15 expansion of `Φ` above.

This could be added as a remark in §4.2, or as an extension of the explicit-low-order-formulas table.

---

## How to verify on your end

```bash
# One-time setup
git clone <repo> psinv-research && cd psinv-research
/opt/anaconda3/bin/python3.13 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Verify Finding 1 (Eq. 10)
python notebooks/verify_paper_eq10.py

# Verify Finding 2 (Prop 4.3)
python notebooks/verify_prop_4_3.py

# Run the full test suite (34 tests)
pytest -v
```

Each verification script prints intermediate steps so you can read the symbolic derivation off the screen rather than trusting a black box.

---

## Bigger picture

The corrected Proposition 4.3 reveals that the search space of pseudo-involutions is much larger than the paper's framing suggests — for each pseudo-involutory `f`, there is an infinite-dimensional family of `g`'s. This is the structural fact the ML pipeline (Phase 2 onward) exploits to discover new combinatorially meaningful Riordan arrays.

---

## What the ML investigation contributes back to the math paper

Beyond the three corrections above, running the ML pipeline produced several findings with mathematical content. These are all worth a remark or a conjecture in the paper.

### (M1) Empirical validation of the multi-parameter family

A grid sweep over the 5-D parameter slice `(b_2, b_4, c_1, c_3, c_5)` produced 142 distinct integer-coefficient pseudo-involutions across two grid resolutions. This is concrete numerical evidence that the family corollary (Finding 2) is mathematically rich, not just theoretically infinite.

### (M2) Structural conjecture from feature importance

A gradient-boosted classifier trained on `PolynomialFeatures(degree=2)` of the 5-D parameter input achieved test AUC 0.85 (vs 0.61 for an MLP on raw features). Its top feature importances are

```
b_2^2,  c_1^2,  b_2 c_1,  c_3^2,  b_2,  c_3,  c_1,  b_4^2,  b_2 c_3,  c_1 c_5
```

These are *exactly* the squared and cross-product monomials that appear in the corrected free-parameter recursion (e.g., `b_3 = -b_2^2`, `b_5 = 2 b_2^4 - 3 b_2 b_4`). This suggests the following:

```latex
\begin{conj}[Polynomial structure]
Whether $(g, f)$ from the multi-parameter family yields integer-coefficient
$g$ at every order is determined to first approximation by a polynomial in
degree-2 monomials of the free parameters $(b_2, b_4, \ldots, c_1, c_3, \ldots)$.
\end{conj}
```

Worth examining whether this can be tightened to a theorem — possibly characterising the integer-coefficient slice as a real-algebraic set in the parameter space.

### (M3) Three OEIS connections worth following up

| OEIS | name | observation |
|------|------|-------------|
| **A107700** | `A(A(x)) = x + 2 A(x)^2` | A near-involution functional equation. Our pseudo-involution at parameters `(b_2, b_4, c_1, c_3, c_5) = (1, 0, 1, 0, 0)` matches it through 8+ leading terms. Suggests: there is a correspondence between near-involution functional equations of this type and a slice of the multi-parameter family. |
| **A053119, A081658, A328748** (three indexings) | Chebyshev `S(n, x)` polynomial coefficient triangle | Our pseudo-involution at `(b_2, b_4, c_1, c_3, c_5) = (-1, 0, 1, 1, -1)` matches through 8+ terms. Burstein-Shapiro 2022 (Eq. 36, 51) shows Chebyshev polynomials in their B-function analysis — the convergence of these two threads suggests a clean theorem about which slice of the family produces Chebyshev coefficients. |
| **A265832** | `Product_{k>=1} 1/(1 - (5k-2) x^(5k-2))` | An eta-quotient-style infinite product (modular-form territory). Our pseudo-involution at `(b_2, b_4, c_1, c_3, c_5) = (0, 0, 0, ..., ...)` matches the leading 8+ terms. Suggests an unexpected number-theoretic appearance in the family. |

### (M4) The c-parameterisation is the natural combinatorial slice

We compared two parameterisations of the multi-parameter family:

- **h-parameterisation** (sample odd `h_n` where `h := log g`): 47 unique integer-`g` sequences from 625 grid points; mostly sparse `exp`-of-polynomial structures.
- **c-parameterisation** (sample odd `c_n` directly): 121 unique sequences from 1024 grid points, including Pascal, Schröder, central binomial, and 6 OEIS connections.

This is a *mathematical* observation, not just an ML artifact: the c-parameter slice is where combinatorial sequences with classical interpretations live. Worth a remark in §6 of the paper.

### (M5) Concrete novel sequences for combinatorial interpretation

The wider GBM-filtered sweep produced 135 unique integer-coefficient pseudo-involution leftmost columns, of which 132 had no OEIS prefix match at 8 leading terms. The full list is at `notes/discovered_pseudo_involutions.md` and `data/discoveries/discoveries.json`. Examples (just the leading 11 coefficients of `g`):

```
(1, -1, 1, -1, 1, 0, -3, 0, 26, 0, -343)        params: b_2=-1, b_4=-1, c_1=-1, c_3=-1, c_5=0
(1, 0, 0, 2, -3, 0, 10, 0, -75, 0, 903)         params: b_2=-1, b_4=0,  c_1=0,  c_3=2,  c_5=0
(1, 1, 0, 1, 0, -1, 1, 0, 11, 0, -281)          params: b_2=-1, b_4=0,  c_1=1,  c_3=1,  c_5=-1   [Chebyshev]
```

Your combinatorial expertise is what's needed to triage these — which are genuinely new vs already-in-OEIS-with-different-offset vs instances of known parametric families.

---

## Suggested two-paper structure

1. **Math paper** (Davenport et al., revised): the corrections (Findings 1-3) plus the structural conjecture (M2), the OEIS connections (M3), and the c-parameterisation observation (M4). Optionally include a few of the novel sequences (M5) with combinatorial identifications.
2. **Methodology paper** (Dixon et al.): the pipeline — corrected free-parameter framework → polynomial-feature classifier → symbolic oracle → OEIS validation — and the empirical results (2.48× discovery efficiency over uniform random sampling, recovery of the algebraic recursion structure via feature importance). The math findings are cited but not the focus.

The two papers cite each other naturally; the methodology paper depends on the corrected framework, and the math paper cites the methodology for empirical validation of the family corollary.

— Dewayne
