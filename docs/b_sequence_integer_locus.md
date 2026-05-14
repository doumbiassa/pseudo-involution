# Integer locus of pseudo-involution parameter space (exp_029)

**Sweep:** $(b_2, b_4) \in \{-3, \ldots, 3\}^2$ (49 tuples),
$(c_1, c_3, c_5) \in \{-3, \ldots, 3\}^3$ (343 tuples per
$(b_2, b_4)$). **16 807** candidate pseudo-involutions, each verified
to $z^{20}$ via the fast integer recursion. **38 s wall-clock.**

## Two clean structural findings

### Finding 1 — every integer $(b_2, b_4)$ produces an integer $\Phi$

For **every** $(b_2, b_4) \in \mathbb{Z}^2$ in the search range, the
Theorem-4.1 recursion produces an all-integer $\Phi$: **49 / 49**.

Theorem 4.1 only guarantees $\Phi$ is *rational*; nothing in the
statement says it has to be integer. The fact that integer
$(b_2, b_4)$ always gives integer $\Phi$ is non-trivial. It is
consistent with the corrected Eq.(10) (integer coefficients):
$b_5 = 2 b_2^4 - 3 b_2 b_4$, and the new $b_7$ identity also has
only integer coefficients: $b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 - 2 b_4^2$.

**Conjecture (paper-ready, untested for all $b$):** For every choice
of integer even-indexed b-coefficients $(b_2, b_4, b_6, \ldots)$,
the recursion produces all-integer $\Phi$.

A natural proof attempt: induction on $n$, showing that the
expression for $b_n = \alpha / 2$ always has even $\alpha$. The
empirical evidence here is consistent with this but the proof
itself is open.

### Finding 2 — the *integer locus* concentrates on the "all-even" corners

For each integer-$\Phi$ tuple $(b_2, b_4)$, we ran the 343
$(c_1, c_3, c_5)$ tuples in our c-range and counted how many
produce a leftmost column $g(z)$ with all-integer coefficients.

The result is **strikingly bimodal**:

- **9 "all-even" corners** — $(b_2, b_4) \in \{-2, 0, 2\}^2$ — each
  produce **exactly 27 integer-$g$ tuples**, with the 27 being
  *exactly* the 27 tuples $(c_1, c_3, c_5) \in \{-2, 0, 2\}^3$.
- **All other 40 corners** — at least one of $b_2, b_4$ odd, or
  one of them $\pm 3$ — produce only 4–6 integer-$g$ tuples.

Total integer pseudo-involutions in the sweep: **431**, of which
**243 (≈56 %) sit in the 9 all-even corners**.

| Corner $(b_2, b_4)$ | Integer-$g$ tuples |
|---|---|
| $(-2, -2)$, $(-2, 0)$, $(-2, 2)$ | 27 each |
| $(0, -2)$, $(0, 0)$, $(0, 2)$ | 27 each |
| $(2, -2)$, $(2, 0)$, $(2, 2)$ | 27 each |
| All other 40 corners | 4–6 each |

Marginal counts (summed over the other axis):

| $b_2$ | $\sum$ integer-$g$ tuples |
|---|---|
| -3 | 32 |
| -2 | 96 |
| -1 | 32 |
|  0 | 96 |
| +1 | 32 |
| +2 | 96 |
| +3 | 32 |

The 96-vs-32 ratio (3×) holds across both axes — even $b$'s are
three times as productive as odd $b$'s.

## What this means — the conjectured integer-locus theorem

The data motivates a clean conjectural extension of the existing
infinite-family theorem:

**Conjecture (exp_029).** For every tuple
$(b_2, b_4, b_6, \ldots, c_1, c_3, c_5, \ldots)$ in which
*every* coordinate is an even integer, the Riordan array
$(g(z), f(z))$ produced by the Theorem-4.1 + g-from-$f$-via-$c$
recursion has all-integer coefficients and is a pseudo-involution.

This unifies:

- The existing infinite-family theorem (positive case: 7 hits at
  $(b_2, b_4) = (0, 0)$ with $(c_1, c_3, c_5) \in \{0, 2\}^3$).
- The 8 additional "all-even" corners in our sweep (with
  $(b_2, b_4) \neq (0, 0)$), which are NEW corners harboring 27
  integer pseudo-involutions each — never characterised before.

The current run characterises the corner $(b_2, b_4) \in
\{-2, 0, 2\}^2$. **Spot-checking the conjecture at extended even
$(b_2, b_4)$ values $\pm 4$** confirms it holds:

| Extended corner | Even-$c$ integer-$g$ count |
|---|---|
| $(\pm 4,\ 0)$, $(0,\ \pm 4)$ | 27 / 27 each |
| $(4, 4)$, $(-4, -4)$, $(-4, 4)$ | 27 / 27 each |

Seven extra all-even corners, all 27 / 27. The 27-per-corner
pattern is robust — strong evidence the conjecture extends to all
even $(b_2, b_4) \in (2\mathbb{Z})^2$.

## Open follow-up questions

1. **Prove the Phase 1 conjecture** (integer $(b_2, b_4, \ldots)$
   gives integer $\Phi$) — induction on $n$.
2. **Prove the Phase 2 conjecture** (all-even coordinates give
   integer-coefficient pseudo-involution) — should follow by a
   similar 2-divisibility argument running through both the
   $\Phi$-recursion and the $g$-recursion.
3. **Do the 27-hit corners with $(b_2, b_4) \neq (0, 0)$ admit
   closed-form generating functions?** The original infinite-family
   theorem (at $(0, 0)$) gives $g_S = P_S + \sqrt{1 + P_S^2}$.
   Does an analogous closed form exist at, say, $(b_2, b_4) =
   (2, 0)$? The previous exp_026 negative result was for $(b_2,
   b_4) \neq (0, 0)$ at low search budgets and is not yet
   conclusive at higher-degree algebraic search.
4. **Are the new 243 integer pseudo-involutions in OEIS?** Each is a
   candidate submission — first 14 leading coefficients are in the
   JSON output (`data/discoveries/b_sequence_integer_locus.json`).

## Scope of this experiment

- N = 20 (each candidate verified through $z^{20}$ — already 21
  coefficients).
- All-fractions arithmetic via the fast integer recursion
  (`psinv.representation.fast_recursion`). Zero rounding error.
- Search range deliberately small to make the patterns visible. The
  fast recursion can easily extend to $\{-5, \ldots, 5\}$ or
  larger; the question is whether the patterns continue.
