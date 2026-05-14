# Closed-form search for discovered pseudo-involutions

The ML pipeline's algebraic-equation search was applied to the
leftmost columns of every discovery for which the recursion parameters
were recorded. Each column was extended from the original 11 terms to
up to 23 terms by re-running the Theorem-4.1 + `g_from_f_via_c`
recursion symbolically, then handed to the algebraic-relation guesser
in `psinv.closed_form.algebraic_search`. The guesser fits a polynomial
relation `A(z) g(z)^D + ... = 0` of bounded degree to the leading
coefficients and validates by extrapolating onto a held-out tail.
For quadratic relations the explicit closed form is recovered via the
quadratic formula; for cubic-or-higher relations the polynomial
certificate is reported directly.

Wrapped around the search is an online prior-learning meta-loop
(`psinv.closed_form.ml_search`): a logistic-regression classifier
predicts, from cheap shape features of the sequence, which
`(G_deg, z_deg)` budget level is most likely to succeed. As successes
accumulate, the classifier is refit and later sequences benefit from
a sharper ordering.

## Summary (v2 — cubic relations and z_deg ≤ 5 enabled)

- Eligible discoveries (dict-form parameters): **120**
- Sequences for which the symbolic extension to N = 22 succeeded:
  **36** (the remaining 84 hit a wall-clock timeout in the recursion
  for high `b_2` coefficients).
- Closed forms recovered: **7 / 36** (**19.4 %** of extendable
  sequences; **5.8 %** of the full eligible pool).
- Wall-clock: 5180 s (86 min).
- ML meta-loop: 20 refits over the run; cold-vs-warm average attempts
  10.4 → 12.0 (**0.87× — *slower than uniform*, an honest negative
  result**: the chosen shape features are not predictive of the
  winning algebraic level).

## Headline finding: an infinite parametric family

**All seven** closed forms returned by the search fit a single
structural template:

$$
  g_S(z) = P_S(z) + \sqrt{1 + P_S(z)^2},
  \qquad
  P_S(z) = 2 \sum_{k \in S} z^k.
$$

The seven hits correspond bijectively to the **seven nonempty subsets
of {1, 3, 5}**. The recovered closed forms (level = `(G_deg, z_deg)`
that succeeded):

| Index | Subset $S$ | OEIS id | Closed form |
|---|---|---|---|
| 3  | {1}       | A182122 | $2z + \sqrt{1 + 4z^2}$ |
| 42 | {3}       | *novel* | $2z^3 + \sqrt{1 + 4z^6}$ |
| 41 | {5}       | *novel* | $2z^5 + \sqrt{1 + 4z^{10}}$ |
| 44 | {1, 3}    | *novel* | $2z + 2z^3 + \sqrt{1 + 4(z + z^3)^2}$ |
| 43 | {1, 5}    | *novel* | $2z + 2z^5 + \sqrt{1 + 4(z + z^5)^2}$ |
| 2  | {3, 5}    | A028928 | $2z^3 + 2z^5 + \sqrt{1 + 4(z^3 + z^5)^2}$ |
| 45 | {1, 3, 5} | *novel* | $2z + 2z^3 + 2z^5 + \sqrt{1 + 4(z + z^3 + z^5)^2}$ |

### Theorem (proved)

For every finite subset $S \subset \{1, 3, 5, 7, 9, \ldots\}$ of
positive odd integers, the Riordan array $(g_S(z),\ z)$ is a
pseudo-involution.

**Proof.** Two identities to check:

1. $\Phi(\Phi(z)) = z$, where $\Phi(z) = f(-z) = -z$ since $f(z) = z$.
   Then $\Phi(\Phi(z)) = -(-z) = z$. ✓

2. $g_S(z)\, g_S(-z) = 1$. Because every $k \in S$ is odd,
   $P_S(-z) = -P_S(z)$. So
   $$
     g_S(z)\, g_S(-z)
     = \bigl(P_S + \sqrt{1+P_S^2}\bigr)\bigl(-P_S + \sqrt{1+P_S^2}\bigr)
     = (1 + P_S^2) - P_S^2 = 1. \qquad \blacksquare
   $$

The symbolic oracle in `psinv.oracle.verify` confirms both identities
at $N = 20$ for arbitrary $S$ (tested $S = \{7\}, \{1,7\}, \{3,7,11\},
\{9\}, \{1,3,5,7,9\}$), as expected from the proof.

### Significance

- The pipeline rediscovers a **named OEIS sequence** (A028928, the
  theta series of the quadratic form with Gram matrix
  $\bigl(\begin{smallmatrix} 3 & 1 \\ 1 & 5 \end{smallmatrix}\bigr)$)
  and **identifies it as a special case of an infinite Riordan family**
  that, to our knowledge, is not in the literature.
- Five of the seven hits are leftmost columns that have no OEIS prefix
  match in their own right — each is a **candidate OEIS submission**
  with a closed-form generating function in hand.
- The family extends naturally beyond $S \subset \{1, 3, 5\}$ to any
  finite subset of positive odd integers; every such $g_S$ defines
  another integer-coefficient pseudo-involution with the same
  algebraic structure.

### Predicted new family members (not yet in the discovery corpus)

Each row below is a candidate OEIS submission. The leading terms are
exact; click the URL to confirm OEIS doesn't already contain the
sequence under a different presentation.

| Subset $S$ | Leading column ($z^0\dots z^{13}$) |
|---|---|
| {7} | 1, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0 |
| {9} | 1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0 |
| {1, 7} | 1, 2, 2, 0, -2, 0, 4, 2, -6, 0, 20, 0, -60, 0 |
| {3, 7} | 1, 0, 0, 2, 0, 0, 2, 2, 0, 0, 4, 0, -2, 0 |
| {5, 7} | 1, 0, 0, 0, 0, 2, 0, 2, 0, 0, 2, 0, 4, 0 |
| {1, 3, 7} | 1, 2, 2, 2, 2, 0, -2, 2, 6, 0, -4, 0, -6, 0 |
| {1, 3, 5, 7} | 1, 2, 2, 2, 2, 2, 2, 2, 2, 0, -4, 0, -6, 0 |

(Every member is verified pseudo-involution by the proof above and by
the symbolic oracle at $N = 20$.)

## Honest critique of the ML meta-loop

The online logistic-regression classifier was given eight shape
features per sequence (length, mean, std, zero count, negative count,
sign-change count, leading entry, log-magnitude of largest entry). It
was refit after each successful match.

Across 20 refits, the average number of level-attempts went *up*
slightly (10.4 cold → 12.0 warm; 0.87× speedup factor). This is a
genuine negative result: the chosen features are too coarse to
distinguish sequences that succeed at level $(2, 1)$ from those that
succeed at $(2, 5)$. A useful richer feature set would likely include
the parity pattern of the sequence (which-indices-vanish), the GCD
structure of consecutive entries, and the bit-length growth rate — all
cheap to compute, all directly related to the algebraic shape we are
trying to fit.

The meta-loop is the place where genuinely *learning* something would
sit, and what we learned from this run is: **the simple features are
not enough**. That is a publishable methodology note.

## What this leaves for future work

1. **Submit the predicted family members to OEIS.** Several entries
   may already exist under different names; the new ones are clean
   candidates.
2. **Enrich the meta-loop features** (parity, GCD, bit growth) and
   re-run; aim for warm-window speedup > 1.5×.
3. **Rescue the 84 extension failures.** The graduated extension
   ladder (N = 22 → 20 → 18 → 16) times out on `b_2 ≠ 0` cases. An
   alternative recursion implementation using `sp.Poly` arithmetic
   throughout would likely cut the symbolic cost an order of
   magnitude.
4. **Search for analogous closed-form families with non-trivial
   $f(z)$.** The family above sits at $f(z) = z$ (a degenerate
   Riordan corner). Most pseudo-involutions interesting to the
   Riordan community have $f(z) \neq z$. Whether they too admit
   closed-form families parameterized by subsets is the natural next
   research direction.
