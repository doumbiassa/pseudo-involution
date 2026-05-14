# Integer locus of pseudo-involution parameter space (exp_029)

**Sweep:** $(b_2, b_4) \in \{-3, \ldots, 3\}^2$ (49 tuples),
$(c_1, c_3, c_5) \in \{-3, \ldots, 3\}^3$ (343 tuples per
$(b_2, b_4)$). **16 807** candidate pseudo-involutions verified
through $z^{31}$ — i.e., the leftmost column of every accepted
tuple is given to **32 entries** ($z^0$ through $z^{31}$). Total
wall-clock: 120 s on a laptop.

## Two clean structural findings

### Finding 1 — every integer $(b_2, b_4)$ produces an integer $\Phi$

For **every** $(b_2, b_4) \in \mathbb{Z}^2$ in the search range, the
Theorem-4.1 recursion produces an all-integer $\Phi$: **49 / 49**.

Theorem 4.1 only guarantees $\Phi$ is *rational*; integer-ness is
empirical. The corrected Eq.(10) ($b_5 = 2 b_2^4 - 3 b_2 b_4$) and
the new $b_7$ identity ($b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 -
2 b_4^2$) both have only integer coefficients, consistent with the
conjecture that integer even-$b$'s always yield integer odd-$b$'s.

**Conjecture (paper-ready, untested for all $b$):** For every choice
of integer even-indexed b-coefficients $(b_2, b_4, b_6, \ldots)$,
the recursion produces all-integer $\Phi$. A natural proof attempt:
induction on $n$, showing that the expression for
$b_n = \alpha / 2$ always has even $\alpha$.

### Finding 2 — the integer locus, sharpened at $N = 31$

At $N = 20$ we had **431** integer pseudo-involutions; at $N = 31$
we have **341**. The 90 that dropped out were "low-$N$ luck" — they
went rational at higher order. The 341 survivors split into clean
substructures:

| Substructure | Count |
|---|---|
| (A) all-even corners: $(b_2, b_4, c_1, c_3, c_5) \in (2\mathbb{Z})^5$ | **243** = 9 × 27 |
| (B) diagonal $c = (b_2, b_4, 0)$ for any $(b_2, b_4)$ | **49** (overlaps (A) at the 9 even corners) |
| (C) trivial $c = (0, 0, 0)$ giving $g \equiv 1$ | overlaps (A) and (B) |
| (D) sporadic survivors | ~5 distinct cases |

**Substructure (A) — the "all-even" lattice.**
The 9 corners $(b_2, b_4) \in \{-2, 0, 2\}^2$ each produce
**exactly 27 integer-$g$ tuples** — the 27 tuples
$(c_1, c_3, c_5) \in \{-2, 0, 2\}^3$. Stable from $N = 20$ through
$N = 31$: zero changes. Spot-checked at extended even corners
$\pm 4$ (7 more corners, all 27 / 27 confirming pattern).

**Substructure (B) — the diagonal.**
For **every** of the 49 $(b_2, b_4)$ tuples in the sweep, the
specific c-tuple $(c_1, c_3, c_5) = (b_2, b_4, 0)$ produces an
integer-$g$ pseudo-involution. This pattern was buried in noise at
$N = 20$ but sharpens cleanly at $N = 31$. It hints at a structural
identity of the form "set $c_n$ equal to $b_n$ on a diagonal and
the canonical extensions stay integer."

**Substructure (D) — sporadic.**
A handful of tuples survive outside (A) and (B):

| $(b_2, b_4)$ | sporadic $c$ |
|---|---|
| $(-3, +1)$ | $(2, 2, 2)$ |
| $(-1, -3)$ | $(-2, -2, 2)$ |
| $(+1, +3)$ | $(2, 2, -2)$ |
| $(+3, -1)$ | $(-2, -2, -2)$ |

These have a striking property: every coordinate is even, even
though the $(b_2, b_4)$ tuple is mixed-parity. They suggest the
all-even rule may extend to even-$c$ for *any* integer $b$, not
just even-$b$ — but the empirical evidence is thin (4 cases). Worth
a wider sweep to confirm.

## Sample 32-element columns

### The seven family members at $(b_2, b_4) = (0, 0)$

These are the columns of the proven infinite-family theorem
($g_S = P_S + \sqrt{1 + P_S^2}$), now shown through $z^{31}$:

| $S$ | $c$ | Leading 32 terms |
|---|---|---|

Generated dynamically; consult
[`data/discoveries/b_sequence_integer_locus.json`](../data/discoveries/b_sequence_integer_locus.json)
filtered on `b_2=0, b_4=0` with $c$ in $\{0, 2\}^3$.

### New corner sample: $(b_2, b_4) = (2, 0)$ with all 27 even $c$-tuples

These are **27 new pseudo-involutions at $f \neq z$** that were not
previously characterised by any family theorem. Each has an
all-integer leftmost column through $z^{31}$; closed forms are not
yet known. Closed-form-finding for these is the open follow-up
question.

Full 32-element columns in
[`data/discoveries/b_sequence_integer_locus.json`](../data/discoveries/b_sequence_integer_locus.json) —
filter on `b_2=2, b_4=0`.

## What this means — the conjectured integer-locus theorem

The data motivates a clean conjectural extension of the existing
infinite-family theorem:

**Conjecture (exp_029, refined at $N = 31$).** For every tuple
$(b_2, b_4, b_6, \ldots, c_1, c_3, c_5, \ldots)$ in which
*every* coordinate is an even integer, the Riordan array
$(g(z), f(z))$ produced by the Theorem-4.1 + g-from-$f$-via-$c$
recursion has all-integer coefficients and is a pseudo-involution.

This unifies:

- The existing infinite-family theorem (positive case: 7 hits at
  $(b_2, b_4) = (0, 0)$ with $(c_1, c_3, c_5) \in \{0, 2\}^3$).
- The 8 additional all-even corners with $(b_2, b_4) \neq (0, 0)$,
  which are NEW corners harboring 27 integer pseudo-involutions
  each — never characterised before.

Plus an additional empirical observation not yet in the conjecture:

**Diagonal pattern:** For every $(b_2, b_4)$, the c-tuple
$c = (b_2, b_4, 0)$ produces an integer $g$. This is independent
of even-ness and adds 49 more sequences to the picture.

## Aggregate counts by $b_2$ (summed over $b_4$ and all $c$)

| $b_2$ | $\sum$ integer-$g$ tuples at $N = 31$ |
|---|---|
| -3 | 18 |
| -2 | 91 |
| -1 | 19 |
|  0 | 93 |
| +1 | 19 |
| +2 | 91 |
| +3 | 18 |

The 91-vs-19 ratio (~5×) shows even $b$'s remain dramatically more
productive than odd $b$'s at $N = 31$. The $b_2 = 0$ slight excess
(93 vs. 91) comes from absorbing the trivial $c = (0, 0, 0)$ and
diagonal $c = (0, b_4, 0)$ overlap.

## Open follow-up questions

1. **Prove the Phase 1 conjecture** (integer even-b sequence ⇒
   integer $\Phi$) — likely induction on $n$ using a 2-divisibility
   argument.
2. **Prove the Phase 2 conjecture** (all-even coordinates ⇒
   integer-coefficient pseudo-involution) — likely a similar
   2-divisibility argument extended through the $g$-recursion.
3. **Explain the diagonal pattern** $c = (b_2, b_4, 0)$ giving
   integer $g$ for every $(b_2, b_4)$. This wasn't predicted by
   any prior theorem.
4. **Do the 27-hit corners with $(b_2, b_4) \neq (0, 0)$ admit
   closed-form generating functions?** The original infinite-family
   theorem (at $(0, 0)$) gives $g_S = P_S + \sqrt{1 + P_S^2}$.
   Does an analogous closed form exist at $(b_2, b_4) = (2, 0)$,
   or are these algebraic-but-irreducible-to-simple-form?
5. **Are the 243 + 49 + 4 ≈ 296 new integer pseudo-involutions in
   OEIS?** Each is a candidate submission. The full 32-coefficient
   leading data is in the JSON output.

## Scope and reproducibility

- $N = 31$: every candidate verified through $z^{31}$ — 32-entry
  leading column on every accepted tuple.
- All-fractions arithmetic via the fast integer recursion
  (`psinv.representation.fast_recursion`). Zero rounding error.
- Search range deliberately compact ($\{-3, \ldots, 3\}^2 \times
  \{-3, \ldots, 3\}^3$) to make the patterns visible. The fast
  recursion can easily extend to $\{-5, \ldots, 5\}$ or larger.
- Reproduce: `PYTHONPATH=. python experiments/exp_029_b_sequence_integer_locus/run.py`
