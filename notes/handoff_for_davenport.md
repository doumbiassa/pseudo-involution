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
and $f(z) = \Phi(-z) = z + z^2 + z^3 + z^4 + z^5 + 3 z^7 + 26 z^9 + 343 z^{11} + \cdots$.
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

The corrected Proposition 4.3 reveals that the search space of pseudo-involutions is much larger than the paper's framing suggests — for each pseudo-involutory `f`, there is an infinite-dimensional family of `g`'s. This is the structural fact the ML pipeline (Phase 2 onward) exploits to discover new combinatorially meaningful Riordan arrays. An early grid sweep at depth `(b_2, b_4) × (c_1, c_3, c_5)` already produced 121 integer-coefficient pseudo-involutions, six of which connect to existing OEIS entries (Chebyshev `S(n,x)` polynomial coefficients, `exp(arcsinh(2x))`, theta series, and a near-involution functional equation `A(A(x)) = x + 2 A(x)^2`) and 114 of which appear novel. The full discovery report is in `notes/discoveries_v1.md`.

I think the cleanest publication path is:

1. A short corrigendum to the 2026 paper covering Findings 1-3 above.
2. A separate ML methodology paper using the corrected framework as the basis for a learned discovery loop.

— Dewayne
