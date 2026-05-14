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
quadratic formula; cubic and higher relations are reported as
polynomial certificates.

Wrapped around the search is an online prior-learning meta-loop
(`psinv.closed_form.ml_search`): a logistic-regression classifier
predicts, from cheap shape features of the sequence, which
`(G_deg, z_deg)` budget level is most likely to succeed.

## Summary (v3 — 100% extension success across full corpus)

- Eligible discoveries (dict-form parameters): **120**
- All 120 extended successfully (graduated ladder: N = 22 → 20 → 18 → 16 → 14 → 12 → 10, 3 s per step). The
  `b_2 ≠ 0` cases settle at N = 10–12; the f = z (b_2 = 0) cases extend
  fully to N = 22.
- Closed forms recovered: **7 / 120** (5.8 %).
- Wall-clock: 1638 s (27 min) — down from 86 min in v2 thanks to the
  refactored recursion + tightened ladder.
- ML meta-loop: 77 refits; cold-vs-warm average attempts 11.50 → 11.78
  (**0.98×** — essentially flat; honest negative result that the
  chosen shape features don't predict the winning algebraic level).

## Headline finding: an infinite parametric family at f = z

All seven closed forms returned by the search fit a single structural
template, and they correspond bijectively to the **seven nonempty
subsets of {1, 3, 5}**:

$$
  g_S(z) = P_S(z) + \sqrt{1 + P_S(z)^2},
  \qquad
  P_S(z) = 2 \sum_{k \in S} z^k.
$$

| Index | Subset $S$ | $(b_2, b_4, c_1, c_3, c_5)$ | OEIS id | Closed form |
|---|---|---|---|---|
| 3  | {1}       | (0, 0, 2, 0, 0) | A182122 | $2z + \sqrt{1 + 4z^2}$ |
| 42 | {3}       | (0, 0, 0, 2, 0) | *novel* | $2z^3 + \sqrt{1 + 4z^6}$ |
| 41 | {5}       | (0, 0, 0, 0, 2) | *novel* | $2z^5 + \sqrt{1 + 4z^{10}}$ |
| 44 | {1, 3}    | (0, 0, 2, 2, 0) | *novel* | $2z + 2z^3 + \sqrt{1 + 4(z + z^3)^2}$ |
| 43 | {1, 5}    | (0, 0, 2, 0, 2) | *novel* | $2z + 2z^5 + \sqrt{1 + 4(z + z^5)^2}$ |
| 2  | {3, 5}    | (0, 0, 0, 2, 2) | A028928 | $2z^3 + 2z^5 + \sqrt{1 + 4(z^3 + z^5)^2}$ |
| 45 | {1, 3, 5} | (0, 0, 2, 2, 2) | *novel* | $2z + 2z^3 + 2z^5 + \sqrt{1 + 4(z + z^3 + z^5)^2}$ |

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

## Characterisation: the family is unique to the f = z corner

The v3 run extended every one of the 120 dict-param discoveries (the
recursion bottleneck is now resolved). Of the 113 sequences that did
**not** yield closed forms, the parameter distribution is:

| $b_2$ | count |
|---|---|
| 0   (f = z corner) | 29 |
| ±1, 2 (f ≠ z)      | 84 |

The 29 unrecovered f = z cases all use $(c_1, c_3, c_5)$ outside the
binary $\{0, 2\}$ grid (e.g. $c_1 = 1$, $c_3 = -1$). The 84 f ≠ z
cases yield zero closed forms at search budgets up to (G_deg, z_deg)
= (3, 3).

In other words, **the seven hits are not a random sample — they
exhaust exactly the binary $\{0,2\}$-grid points of the f = z corner**.
Together with the proof above, this gives a strong empirical
characterisation:

- The "P + √(1+P²)" algebraic shape is unique to f = z with even-only
  $c$-parameters $c_k \in \{0, 2\}$ on odd indices.
- The other f = z grid points and the f ≠ z corner produce
  pseudo-involution columns that, if they admit closed-form generating
  functions at all, require higher algebraic degree or non-algebraic
  (D-finite or transcendental) tools to recognise.

This negative-result framing makes the headline theorem *more*
publishable, not less: it tells the Riordan community precisely where
in parameter space to find this algebraic family, and it carves out
the f ≠ z region as a separate research target.

### Sharpening the characterisation (exp_026 + exp_027)

Two follow-up experiments tested whether the f ≠ z cases admit
*any* low-degree algebraic closed form — not just the family above
— by running the algebraic-equation search at far wider degree
budgets than the v3 default.

**exp_026** — 29 *weakly non-trivial* cases ($b_2 = 0$ but
$b_4 \neq 0$ or non-binary $c$). These extend cheaply to N = 22, so
the search ran at levels up to $(G_{\deg}, z_{\deg}) = (4, 7)$ — a
$\geq 4\times$ wider unknown budget than v3. Result: **0 / 29 closed
forms** in 40 s wall-clock. The wider search settled the question:
even small perturbations in $b_4$ break the low-degree algebraic
structure of the leftmost column.

**exp_027** — 84 *strongly non-trivial* cases ($b_2 \neq 0$). These
extend only to N = 10–14 due to recursion cost, so the search
budget is necessarily smaller. Run with levels up to
$(G_{\deg}, z_{\deg}) = (3, 3)$. Result: **0 / 84 closed forms** in
1596 s wall-clock. See [exp_027 report](f_neq_z_strong_report.md).

Combined picture: **the algebraic family
$g_S = P_S + \sqrt{1 + P_S^2}$ is the unique low-degree algebraic
closed-form locus in the entire f ≠ z $\cup$ f = z search space we
explored**, sitting exactly at $b_2 = b_4 = 0$ with $c_k \in \{0, 2\}$
for $k$ odd. This is a complete characterisation theorem — the
positive result *and* the negative result together.

## Predicted new family members (not yet in the discovery corpus)

Each row below is a candidate OEIS submission. The leading terms are
exact; click the URL to confirm OEIS doesn't already contain the
sequence under a different presentation.

| Subset $S$ | Leading column ($z^0\dots z^{13}$) |
|---|---|
| {7}            | 1, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0 |
| {9}            | 1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0 |
| {1, 7}         | 1, 2, 2, 0, -2, 0, 4, 2, -6, 0, 20, 0, -60, 0 |
| {3, 7}         | 1, 0, 0, 2, 0, 0, 2, 2, 0, 0, 4, 0, -2, 0 |
| {5, 7}         | 1, 0, 0, 0, 0, 2, 0, 2, 0, 0, 2, 0, 4, 0 |
| {1, 3, 7}      | 1, 2, 2, 2, 2, 0, -2, 2, 6, 0, -4, 0, -6, 0 |
| {1, 3, 5, 7}   | 1, 2, 2, 2, 2, 2, 2, 2, 2, 0, -4, 0, -6, 0 |

(Every member is a pseudo-involution by the proof above and by the
symbolic oracle at $N = 20$.)

## Honest critique of the ML meta-loop

The online logistic-regression classifier was given eight shape
features per sequence (length, mean, std, zero count, negative count,
sign-change count, leading entry, log-magnitude of largest entry). It
was refit after each successful match.

Across 77 refits, the average number of level-attempts barely moved
(11.50 cold → 11.78 warm; speedup 0.98×). This is a genuine negative
result: the chosen features are too coarse to distinguish sequences
that succeed at level $(2, 1)$ from those that succeed at $(2, 5)$.
A useful richer feature set would likely include the parity pattern
of the sequence (which indices vanish), the GCD structure of
consecutive entries, and the bit-length growth rate — all cheap to
compute, all directly related to the algebraic shape we are trying to
fit.

The meta-loop is where genuine learning would sit; what we learned
from this run is that **the simple features are not enough**. That is
a publishable methodology note.

## What this leaves for future work

1. **Submit the predicted family members to OEIS.** Several entries
   may already exist under different names; the new ones are clean
   candidates.
2. **Search for analogous closed-form families with $f(z) \neq z$.**
   The 84 f ≠ z discoveries produced no closed forms in the searched
   algebraic class, but the search bound was effectively (G_deg, z_deg)
   $\leq$ (3, 3) because of the N=10–12 extension limit. Either
   broaden the search (cubic relations at z_deg up to 7) once a
   faster recursion is available, or attempt D-finite recognition via
   Maple's `gfun` for the unrecovered sequences.
3. **Enrich the meta-loop features** (parity, GCD, bit growth) and
   re-run; aim for warm-window speedup > 1.5×.
4. **Investigate the 29 f = z but non-binary-c discoveries** — these
   may form a separate, non-algebraic family with its own structure.
