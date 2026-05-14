"""
Automatic theorem generation from discovered pseudo-involutions.

Phase 1 of the auto-theorem pipeline. The 357 unique discoveries from
exp_021_dedupe_discoveries are points in a five-dimensional parameter
space (b_2, b_4, c_1, c_3, c_5). Many of them lie on parametric curves:
fix four coordinates, let the fifth vary, and the witness coefficients
trace a polynomial path through the lattice. Whenever the discoveries
densely populate such a curve, the underlying recursion (Theorem 4.1
plus g_from_f_via_c) instantiated with the varying coordinate left
symbolic gives a *symbolically verified* one-parameter family of
pseudo-involutions.

Pipeline:

    discoveries.json
        |
        v
    cluster_detector  (group by 4 fixed + 1 varying axis)
        |
        v
    conjecture_generator  (substitute a sympy symbol for the varying
                           coordinate, run the recursion, get
                           (g(a, z), f(a, z)) as polynomials in a)
        |
        v
    verifier  (a) reproduce every witness leftmost column by
                  substituting the witness's integer a value;
              (b) call is_pseudo_involution symbolically with a
                  treated as a free indeterminate, mod z^N.
        |
        v
    output: theorem statements + symbolic family forms.

Theorems certified by (b) are valid mod z^N over any commutative ring
of characteristic zero; the Phase 3 symbolic prover (planned) will
attempt to lift them to all-order identities.
"""

from psinv.theorems.cluster_detector import detect_one_param_clusters
from psinv.theorems.conjecture_generator import build_symbolic_family
from psinv.theorems.verifier import verify_family

__all__ = [
    "detect_one_param_clusters",
    "build_symbolic_family",
    "verify_family",
]
