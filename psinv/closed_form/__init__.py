"""
Closed-form recognition for discovered pseudo-involutions.

Three strategies are tried, in order:

  1. OEIS-based:  for discoveries that prefix-match an OEIS entry,
                  parse the entry's `formula` field for `G.f.:` lines
                  and use the OEIS-blessed closed form.

  2. Sympy-based: for novel discoveries, attempt to recognise the
                  truncated leftmost-column polynomial as a known
                  pattern (rational, algebraic, hypergeometric) using
                  sympy.simplify and sympy.series.formal.fps.

  3. Recursion-based: for parameter tuples with sparse free parameters
                  (e.g. only b_2 nonzero), Phi(z) has a known closed
                  form (linear-fractional, etc.); we substitute the
                  specific parameter values to specialise it.

The Riordan calculator at https://riordancalculator.com can be used
to verify any proposed closed form by computing the resulting
Riordan array's leftmost column.
"""

from psinv.closed_form.oeis_extractor import (
    extract_gf_from_oeis,
    extract_gf_lines,
)
from psinv.closed_form.symbolic_guess import guess_gf

__all__ = ["extract_gf_from_oeis", "extract_gf_lines", "guess_gf"]
