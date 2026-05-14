# What's new — for Davenport

A focused, honest summary of every novel contribution produced by
this project, written for the senior author on the 2026
*Constructing Pseudo-Involutions in the Riordan Group* paper.
Everything below is either (a) a correction to the existing
manuscript, (b) a new theorem we can prove, or (c) an empirical
conjecture supported by computational evidence.

## (a) Corrections to the existing manuscript

### Correction 1 — Equation (10), sign + coefficient

**Paper claims:** $b_5 = -3 b_2 b_4 - b_2^4$.

**Correct:** $b_5 = 2 b_2^4 - 3 b_2 b_4$.

Verification (multi-method, independently computed) in
[`notebooks/verify_paper_eq10.py`](../notebooks/verify_paper_eq10.py).
At $b_2 = b_4 = 1$, the paper's value $b_5 = -4$ produces
$[z^5] \Phi(\Phi(z)) = 6 \neq 0$; the corrected value $b_5 = -1$
makes $\Phi(\Phi(z)) = z$ exactly through order 15.

### Correction 2 — Proposition 4.3 overclaims uniqueness

**Paper claims:** the $[z^n]$ equation has coefficient $2$ on $c_n$
for every $n$ (so $c_n$ is uniquely determined).

**Correct:** the coefficient on $c_n$ at degree $n$ is exactly
$1 + (-1)^n$. So:

- **$n$ even:** coefficient $= 2$, $c_n$ uniquely determined ✓
- **$n$ odd:** coefficient $= 0$, $c_n$ is *free*; the equation is a
  consistency constraint that is automatically satisfied for
  pseudo-involutory $f$.

**Corollary (the corrected statement).** For every pseudo-involutory
$f$, the set of $g$'s making $(g, f)$ a Riordan pseudo-involution
is *infinite-dimensional*, parameterised by one free odd-indexed
coefficient $c_n$ per odd $n \geq 1$. Proposition 5.2's
one-parameter family $((1-az)^r, z/(1-az))$ is one
one-parameter slice of this larger family.

Verification in
[`notebooks/verify_prop_4_3.py`](../notebooks/verify_prop_4_3.py).

## (b) New companion identity

By the same Taylor-expansion method as Eq.(10):

$$b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 - 2 b_4^2.$$

Verified at $(b_2, b_4, b_6) = (1, 1, 0)$: forced $b_7 = -13 + 18 - 0
- 2 = 3$, and the recursion confirms this. The same identity is
embedded in `psinv/representation/fast_recursion.py` as a computed
output.

## (c) New theorem — an infinite family of integer-coefficient pseudo-involutions

**Theorem.** For every finite subset $S \subset \{1, 3, 5, 7, 9, \ldots\}$
of positive odd integers, the Riordan array $(g_S(z), z)$ with

$$g_S(z) = P_S(z) + \sqrt{1 + P_S(z)^2}, \qquad
  P_S(z) = 2 \sum_{k \in S} z^k$$

is a pseudo-involution.

**Proof.** Two identities:

1. $\Phi(\Phi(z)) = z$. Trivially: $f(z) = z$ gives $\Phi(z) =
   f(-z) = -z$, so $\Phi(\Phi(z)) = -(-z) = z$. ✓

2. $g_S(z)\, g_S(-z) = 1$. Because every $k \in S$ is odd,
   $P_S(-z) = -P_S(z)$. So
   $$g_S(z)\, g_S(-z)
     = (P_S + \sqrt{1+P_S^2})(-P_S + \sqrt{1+P_S^2})
     = (1 + P_S^2) - P_S^2 = 1. \quad \blacksquare$$

The pipeline rediscovered all seven nonempty subsets of $\{1, 3, 5\}$,
recovering OEIS sequences A028928 (Gram-matrix $[3,1;1,5]$ theta
series) and A182122 as parametric specialisations of this family,
plus five novel candidate OEIS submissions (the other five subsets
of $\{1, 3, 5\}$).

**Generalisation (immediate corollary, proved):** the same formula
works with each $c_k$ ranging over $\{-2, 0, 2\}$ (not just
$\{0, 2\}$), since $P_S$ stays odd regardless of sign. That gives
$3^3 = 27$ pseudo-involutions per "corner" of the search space.

**Characterisation (exp_026 + exp_027):** outside the
$(b_2, b_4) = (0, 0)$ corner, **0 / 113** of the discoveries
admit a low-degree algebraic closed form (search budgets up to
$(G_{\deg}, z_{\deg}) = (4, 7)$ for the 29 "weak" cases,
$(3, 3)$ for the 84 "strong" cases). The family above is the
unique algebraic-closed-form locus among the configurations our
pipeline sampled.

## (d) Empirical findings — paper-worthy but proofs open

### Finding 1 — integer $\Phi$ from integer even-b's

For every $(b_2, b_4) \in \{-3, \ldots, 3\}^2$ tested (49 / 49 in
exp_029), the Theorem-4.1 recursion produces an all-integer $\Phi$.
Theorem 4.1 only guarantees rationality.

**Conjecture:** for every integer even-b sequence $(b_2, b_4, b_6, \ldots)$,
the forced odd-b's are integer. **Proof sketch (induction on $n$):**
the equation for $b_n$ is $-2 b_n = \alpha(\text{lower } b\text{'s})$;
empirically $\alpha$ is always even. A clean induction should establish
this.

### Finding 2 — the integer-locus conjecture (exp_029, refined at $N = 31$)

For every tuple in which **every coordinate is an even integer**:

$$(b_2, b_4, b_6, \ldots, c_1, c_3, c_5, \ldots) \in (2\mathbb{Z})^*,$$

the recursion produces an integer-coefficient pseudo-involution.

Empirically verified for $(b_2, b_4) \in \{-2, 0, 2\}^2$ with
$(c_1, c_3, c_5) \in \{-2, 0, 2\}^3$ through truncation $z^{31}$:
**243 / 243** tuples are integer-valued. Spot-checked at extended
corners $(b_2, b_4) \in \{(\pm 4, 0), (0, \pm 4), (\pm 4, \pm 4)\}$:
**7 / 7** more corners give 27 / 27 each.

If true, this unifies the headline theorem ($g_S = P_S + \sqrt{1+P_S^2}$
at $(0, 0)$) with **8 newly-discovered corners** at
$(\pm 2, 0), (0, \pm 2), (\pm 2, \pm 2)$, each harbouring 27 integer
pseudo-involutions. The corresponding closed forms (if any) are
not yet known — this is the most concrete open question the
project leaves.

### Finding 3 — the diagonal identity

For every $(b_2, b_4)$ in our search range (49 / 49 in exp_029),
the c-tuple $(c_1, c_3, c_5) = (b_2, b_4, 0)$ produces an
integer-coefficient pseudo-involution.

This pattern is independent of even-ness and was buried in noise
at low $N$; it sharpens cleanly at $N = 31$. The structural
identity behind it is open.

### Finding 4 — non-negativity (negative result)

For every nonempty $S \subset \{1, 3, 5, 7, 9, 11, 13\}$ (127 subsets):
the column $g_S$ goes negative at some index $\leq z^{52}$.
**Proof:** $\sqrt{1 + 4u}$ has alternating signs in its binomial
expansion past the first term, so $g_{\{k\}}$ first goes negative
at index $4k$. For multi-element $S$, cross-terms in $P_S^2$ make it
go negative sooner.

Implication: the family is *inherently algebraic*, not
combinatorial — its leftmost columns are signed generating
functions, not counting sequences.

## (e) Five candidate OEIS submissions

Each is a leftmost column with a closed-form generating function in
hand. Each was verified novel by strict prefix-check against OEIS
(loose substring matches all diverge by position 15 because our
sequences have negative entries and the loose matches are
non-negative). Closed forms in hand:

| $S$ | First 14 terms | $g(z)$ |
|---|---|---|
| $\{3\}$ | 1, 0, 0, 2, 0, 0, 2, 0, 0, 0, 0, 0, $-2$, 0 | $2z^3 + \sqrt{1 + 4z^6}$ |
| $\{5\}$ | 1, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0 | $2z^5 + \sqrt{1 + 4z^{10}}$ |
| $\{1, 3\}$ | 1, 2, 2, 2, 2, 0, $-2$, 0, 2, 0, 0, 0, $-6$, 0 | $2z + 2z^3 + \sqrt{1 + 4(z + z^3)^2}$ |
| $\{1, 5\}$ | 1, 2, 2, 0, $-2$, 2, 8, 0, $-18$, 0, 54, 0, $-176$, 0 | $2z + 2z^5 + \sqrt{1 + 4(z + z^5)^2}$ |
| $\{1, 3, 5\}$ | 1, 2, 2, 2, 2, 2, 2, 0, $-2$, 0, 2, 0, $-2$, 0 | $2z + 2z^3 + 2z^5 + \sqrt{1 + 4(z + z^3 + z^5)^2}$ |

Plus infinitely many more predicted by the theorem at higher $k$:
$\{7\}, \{9\}, \{1, 7\}$, $\{3, 7\}$, etc. (all verified at $N = 20$
via the symbolic oracle).

## (f) Open follow-up questions

1. **Prove the Finding 1 conjecture** (integer even-b's force
   integer Phi). Induction on $n$ with a 2-divisibility lemma.
2. **Prove the Finding 2 conjecture** (the all-even integer-locus
   theorem). Should follow from a similar 2-divisibility argument
   running through both recursions.
3. **Find closed forms at the 8 new all-even corners
   $(b_2, b_4) \neq (0, 0)$.** Each harbours 27 integer
   pseudo-involutions whose closed forms (if simple) would extend
   the headline theorem to a wider family. The next experiment in
   the pipeline (exp_030) takes this on.
4. **Explain the diagonal identity** $c = (b_2, b_4, 0) \Rightarrow$
   integer $g$. No prior theorem predicts this.
5. **Submit the 5 novel sequences to OEIS.** Each has a closed-form
   $g$ in hand and a one-line proof of the
   $g(z) g(-z) = 1$ identity. Estimated effort: 15 min per submission.

## (g) Where everything lives

- All math findings + theorem statements: this document.
- 5 novel sequences walked through at basic-algebra level:
  [`docs/five_new_sequences_explained.md`](five_new_sequences_explained.md).
- Full theorem + proof + characterisation:
  [`docs/closed_form_search.md`](closed_form_search.md).
- 100-term family columns + non-negativity proof:
  [`docs/long_columns_and_nonneg_analysis.md`](long_columns_and_nonneg_analysis.md).
- Integer-locus analysis (exp_029) + 32-term columns:
  [`docs/b_sequence_integer_locus.md`](b_sequence_integer_locus.md) +
  [`docs/integer_locus_columns_full.md`](integer_locus_columns_full.md).
- LaTeX-ready paper handoff (older, doesn't yet include the
  family theorem):
  [`manuscripts/handoff_for_davenport.tex`](../manuscripts/handoff_for_davenport.tex).
- Reproducibility: every experiment driver in
  [`experiments/`](../experiments/) ships with a `run.py` and a
  log; rerun any of them with `PYTHONPATH=. python experiments/<name>/run.py`.
- Test suite: 58+ tests passing.
