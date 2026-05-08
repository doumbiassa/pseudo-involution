# Paper corrections — Davenport, Dixon, Doumbia (2026)

*Draft note for the co-authors. Two errors uncovered while building the
ML search infrastructure in `~/Documents/pseudo-involutions-ml`. Both
are independently verified by symbolic and numerical means; the
verification scripts are in `notebooks/verify_paper_eq10.py` and
`notebooks/verify_prop_4_3.py`.*

---

## Summary

| Location | Issue | Correction |
|----------|-------|------------|
| Equation (10) and Example 5.6 | Sign error and wrong leading coefficient on `b_2^4` term | `b_5 = 2 b_2^4 - 3 b_2 b_4` |
| Proposition 4.3 | Overclaims uniqueness — odd-`n` constraints are independent of `c_n` | At each odd `n`, `c_n` is a free parameter |

Neither error invalidates the paper's main results (Theorems 3.2 and 4.1, Corollary 3.3, Propositions 5.1 and 5.2 are all correct as stated). Both can be addressed by an erratum that revises Equation (10), the worked Example 5.6, and the proof of Proposition 4.3.

---

## Finding #1 — Equation (10) sign + coefficient error

### Paper's claim

Equation (10) of the paper states (with `b_3 = -b_2^2` already substituted):

> `b_5 = -3 b_2 b_4 - b_2^4`

Example 5.6 then sets `b_2 = b_4 = 1, b_{2k} = 0 for k ≥ 3` and asserts

> `Φ(z) = -z + z^2 - z^3 + z^4 - 4 z^5 + ...`

### Verification

Independent direct derivation (via the Faà di Bruno expansion of `P(-z + P(z)) - P(z)` at degree 5) yields

```
[z^5] equation:  4 b_2^4 - 6 b_2 b_4 - 2 b_5  =  0
```

Solving for `b_5`:

```
b_5 = 2 b_2^4 - 3 b_2 b_4
```

The same value comes out of an independent SymPy recursion that solves `[z^k] Φ(Φ(z)) = 0` order by order. Numerically, with random `b_2, b_4 ∈ [-0.5, 0.5]` and the corrected `b_5`, the residual `|Φ(Φ(z)) - z|` over `|z| ≤ 0.05` is `~10^{-15}` (machine precision). The corrected `Φ` further satisfies `Φ(Φ(z)) = z` symbolically through order 15.

With the paper's value `b_5 = -4` for Example 5.6, by contrast, `[z^5] Φ(Φ(z)) - z = 6 ≠ 0`; that `Φ` is not an involution.

### Tension with the abstract

The paper's abstract states that *"All identities have been symbolically verified in SageMath through order n = 20."* For Example 5.6 this would require either (a) the worksheet used a different formula than the typeset Eq. (10), or (b) the verification claim is itself overstated. We recommend consulting the Appendix A worksheet to determine which.

### Corrected Example 5.6

With `b_2 = b_4 = 1` and all higher even `b_{2k} = 0`, the corrected recursion gives

```
Φ(z) = -z + z^2 - z^3 + z^4 - z^5 + 3 z^7 - 26 z^9 + 343 z^{11} - 6251 z^{13} + 150611 z^{15} + ...
```

(All odd-indexed coefficients computed by the recursion of Theorem 4.1; even-indexed coefficients are 0 except for `b_2 = b_4 = 1`.)

### New result at the next order

A new `b_7` formula, derived by the same method:

```
b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 - 2 b_4^2
```

Sanity check: with `(b_2, b_4, b_6) = (1, 1, 0)` this gives `b_7 = -13 + 18 - 0 - 2 = 3`, which agrees with the order-15 recursion above.

---

## Finding #2 — Proposition 4.3 overclaims uniqueness

### Paper's claim

Proposition 4.3 asserts that for fixed pseudo-involutory `f`, the equation `g(z) g(-f(z)) = 1` with `g(0) = 1` determines all coefficients `c_n` of `g` uniquely via a triangular system "with leading coefficient 2." The proof in the paper itself acknowledges difficulty at odd `n` ("the more careful analysis shows that c_n appears with total coefficient 2") but ultimately states the system is triangular with a nonzero diagonal at every step.

### Verification

By direct expansion, the coefficient on `c_n` at `[z^n]` of `g(z) g(-f(z)) - 1` is

```
   1 + (-f'(0))^n  =  1 + (-1)^n  =  { 2  for even n,
                                     { 0  for odd n.
```

The two contributions to `c_n`:
- From `(i = n, j = 0)`: `c_n · 1 · 1 = c_n`.
- From `(i = 0, j = n, k = n)`: `1 · c_n · [z^n](-f)^n = c_n · (-f'(0))^n`.

For pseudo-involutory `f` we have `f'(0) = 1` (Corollary 3.3), so `(-f'(0))^n = (-1)^n`.

SymPy confirms this on the truncated symbolic case (general `f, g` truncated to degree 4):

| `n` | coefficient on `c_n` at `[z^n]` |
|-----|---------------------------------|
| 1 | 0 |
| 2 | 2 |
| 3 | 0 |
| 4 | 2 |

### Consequence

At each odd `n`, the `[z^n]` equation is independent of `c_n` and serves as a consistency constraint on `c_1, ..., c_{n-1}`. For pseudo-involutory `f` this constraint is automatically satisfied — verified at orders 1, 3, 5, 7, 9 for Pascal, central binomial, big Schröder, and the Catalan companion.

So pseudo-involutions sharing a fixed `f` form an **infinite-dimensional family**, with one free parameter at each odd index.

### Reconciliation with Proposition 5.2

Proposition 5.2 of the same paper observes that `((1 - a z)^r, z/(1 - a z))` is a pseudo-involution for *every* `r`. This is the one-parameter slice through the larger family obtained by setting `h_n = -r a^n / n` for all `n` (where `h := log g`). The full family is obtained by allowing the odd-`n` `h_n` to vary independently.

### Concrete witnesses

With `f = z/(1 - z)` (Pascal's `f`) and varying `(c_1, c_3, c_5)`:

| `(c_1, c_3, c_5)` | leading 6 coefficients of `g` | in `(1-z)^r` family? |
|-------------------|--------------------------------|----------------------|
| `(1, 1, 1)` | `1, 1, 1, 1, 1, 1` | yes, `r = -1` (Pascal) |
| `(-1, -1, -1)` | `1, -1, 0, 0, 0, 0` | yes, `r = 1` (`g = 1 - z`) |
| `(1, 0, 0)` | `1, 1, 1, 2/3, 1/6, -1/30` | **no** |
| `(1, 1, 0)` | `1, 1, 1, 5/3, 8/3, 37/15` | **no** |
| `(2, -1, 0)` | `1, 2, 3, 7/3, -5/6, -22/5` | **no** |

All five pass the symbolic pseudo-involution check at order 8.

---

## Suggested erratum content

1. **Replace Eq. (10)** with `b_5 = 2 b_2^4 - 3 b_2 b_4` and update the proof's degree-5 derivation (a few lines).
2. **Update Example 5.6** with the corrected `Φ(z) = -z + z^2 - z^3 + z^4 - z^5 + ...` and remove the spurious "`- 4 z^5`" claim.
3. **Restate Proposition 4.3** to say: "the `[z^n]` equation determines `c_n` uniquely for even `n`; for odd `n` it is independent of `c_n` and amounts to a consistency constraint on `c_1, ..., c_{n-1}` that is automatically satisfied for any pseudo-involutory `f`. The resulting family of `g`'s sharing a fixed `f` is infinite-dimensional, with one free parameter at each odd index."
4. **Optionally include the new `b_7` formula** (Section 4.2) and note the connection between the multi-parameter `g`-family and Prop 5.2 as one slice.

The new results extend rather than contradict the paper's framework.

---

## Reproducibility

```bash
cd ~/Documents/pseudo-involutions-ml
source .venv/bin/activate
python notebooks/verify_paper_eq10.py
python notebooks/verify_prop_4_3.py
pytest -v   # 33 tests, all pass
```

— corrections drafted 2026-05-08
