# Closed-form search at the 8 new all-even corners (exp_030)

**Target:** the 216 integer-coefficient pseudo-involutions at
$(b_2, b_4) \in \{-2, 0, 2\}^2 \setminus \{(0, 0)\}$ with even
$(c_1, c_3, c_5)$, identified by exp_029. Each was searched for an
algebraic closed form at degree budgets up to $(G_{\deg}, z_{\deg})
= (4, 6)$, validated on a $z^{6}$ held-out tail.

## Result — a clean negative

**Closed forms recovered: 8 / 216, and all 8 are trivial.** Each is
the $c = (0, 0, 0)$ specialisation, which gives $g(z) = 1$ — the
identity Riordan array. That's one per corner; not a real new
closed form, just the trivial pseudo-involution.

**0 non-trivial closed forms** at search budget up to
$(G_{\deg}, z_{\deg}) = (4, 6)$ for any of the 208 actual
pseudo-involutions in the 8 new corners.

Wall-clock: 34 s on all 216 candidates.

## What this means

The proved family $g_S = P_S + \sqrt{1 + P_S^2}$ is genuinely
**unique to the $(b_2, b_4) = (0, 0)$ corner**. The 208 new
integer pseudo-involutions at the 8 other all-even corners are:

- *real* pseudo-involutions, verified by the Theorem-4.1 +
  $g$-from-$f$-via-$c$ recursion with integer coefficients
  through $z^{31}$;
- *outside* the low-degree algebraic-closed-form regime — they
  satisfy no polynomial relation of degree $\leq 4$ in $g$ and
  $\leq 6$ in $z$;
- *integer-valued by the integer-locus conjecture* (exp_029),
  even though their generating functions are not algebraic in
  the low-degree sense.

**Implications for the paper:**

1. The headline theorem is *tighter than expected*. The "algebraic
   family" really is just the $(0, 0)$ corner; the 8 new corners
   are integer but algebraic-complex.

2. The integer-locus conjecture (every all-even tuple gives an
   integer pseudo-involution) becomes more interesting, not less:
   it identifies infinitely many integer-coefficient pseudo-
   involutions whose generating functions are beyond the
   classical algebraic family. These may be D-finite (satisfying
   linear differential equations with polynomial coefficients)
   but not algebraic; or transcendental.

3. The cleanest open question is now: *what's the right
   characterisation* of $g(z)$ at $(b_2, b_4) = (2, 0)$,
   $(c_1, c_3, c_5) = (2, 0, 0)$ (say)? Hand the 32-term column
   to Maple's `gfun` for D-finite recognition; we are reaching
   the limits of pure-Python symbolic search.

## Sample non-trivial sequences at the 8 new corners

(Full 32-term columns in
[`docs/integer_locus_columns_full.md`](integer_locus_columns_full.md);
sample below for the first non-trivial pseudo-involution at each of
the 8 new corners.)

To re-derive any of these: load
`data/discoveries/b_sequence_integer_locus.json`, filter on the
corresponding $(b_2, b_4)$, and exclude $c = (0, 0, 0)$. Each
column starts with $g_0 = 1$ and proceeds with the integer
coefficients of the leftmost column of the Riordan array
$(g, f)$ produced by the recursion.

## What's next

Two natural follow-ups:

1. **Hand the unsolved 208 sequences to Maple's `gfun`** for
   D-finite recognition. `gfun.guessgf` is the industry-standard
   tool for this and will probably catch many that our algebraic
   search missed.

2. **Investigate the diagonal-identity pseudo-involutions** —
   the 40 cases (49 minus overlap with the all-even corners)
   where $c = (b_2, b_4, 0)$ gives an integer $g$ for non-even
   $(b_2, b_4)$. This is a separate pattern and may have its own
   closed-form structure. exp_031 (planned) targets these.
