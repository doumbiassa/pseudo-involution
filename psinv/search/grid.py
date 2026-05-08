"""
Grid search over the pseudo-involution parameter space.

The search axes are:

    even-Phi parameters   (b_2, b_4, b_6, ...)   -- choose Phi (hence f)
    odd-h parameters       (h_1, h_3, h_5, ...)   -- choose g within the
                                                    multi-parameter family
                                                    sharing that f.

For each grid point, the pipeline `psinv.make_pseudo_involution` constructs
the truncated (g, f). We then score:

    oracle_passes : bool   -- does (g, f) pass the symbolic check?
    integer_g     : bool   -- are all coeffs of g, up to z^N, integers?
    integer_f     : bool   -- ditto for f.
    leftmost_g    : tuple  -- coefficients of g (for OEIS-style lookup).
    first_f       : tuple  -- coefficients of f.

The oracle should always pass given correct recursion; we still check as a
sanity guard against numerical/symbolic degeneracies.
"""
from __future__ import annotations

from itertools import product
from typing import Iterable, Iterator

import sympy as sp

from psinv import make_pseudo_involution
from psinv.oracle.verify import is_pseudo_involution

z = sp.Symbol("z")


def is_integer_polynomial(expr, N: int) -> bool:
    """True iff coefficients of z^0 ... z^N in `expr` are all integers."""
    poly = sp.expand(expr)
    for k in range(N + 1):
        c = sp.simplify(poly.coeff(z, k))
        if c.is_integer is not True:
            return False
    return True


def coefficient_tuple(expr, N: int) -> tuple:
    """Return coefficients of z^0 ... z^N as a tuple of sympy expressions."""
    poly = sp.expand(expr)
    return tuple(sp.simplify(poly.coeff(z, k)) for k in range(N + 1))


def grid_search(
    even_grid: Iterable,
    odd_grid: Iterable,
    num_even: int,
    num_odd: int,
    N: int = 8,
    skip_oracle: bool = False,
    parameterise: str = "c",
) -> Iterator[dict]:
    """
    Sweep the Cartesian product of `even_grid^num_even` x `odd_grid^num_odd`
    and yield a result dict for every grid point.

    Parameters
    ----------
    even_grid : iterable of values
        Candidate values for each b_{2i} (i = 1, ..., num_even).
    odd_grid : iterable of values
        Candidate values for each free odd parameter
        (h_{2i-1} or c_{2i-1} depending on `parameterise`).
    num_even, num_odd : int
        Number of even Phi parameters and odd parameters to vary.
    N : int
        Truncation order.
    skip_oracle : bool
        If True, do not run the oracle check on each candidate.
    parameterise : {"c", "h"}
        How to sample the multi-parameter g-family. "c" samples the
        odd c_n directly (good for integer g); "h" samples odd h_n
        in log g (good for symmetry-respecting choices).

    Yields
    ------
    dict with keys: even_params, odd_params, g, f, oracle_passes,
                    integer_g, integer_f, leftmost_g, first_f, parameterise.
    """
    if parameterise not in ("c", "h"):
        raise ValueError(f"parameterise must be 'c' or 'h', got {parameterise!r}")
    even_grid = list(even_grid)
    odd_grid = list(odd_grid)
    for even_vals in product(even_grid, repeat=num_even):
        even_params = {2 * (i + 1): v for i, v in enumerate(even_vals)}
        for odd_vals in product(odd_grid, repeat=num_odd):
            try:
                if parameterise == "c":
                    g, f = make_pseudo_involution(
                        even_params, N=N, odd_c_values=odd_vals,
                    )
                else:
                    g, f = make_pseudo_involution(
                        even_params, N=N, odd_h_values=odd_vals,
                    )
            except Exception:  # noqa: BLE001
                continue

            if skip_oracle:
                ok = None
            else:
                try:
                    ok = is_pseudo_involution(g, f, N=N)
                except Exception:  # noqa: BLE001
                    ok = False

            yield {
                "even_params": dict(even_params),
                "odd_params": tuple(odd_vals),
                "parameterise": parameterise,
                "g": g,
                "f": f,
                "oracle_passes": ok,
                "integer_g": is_integer_polynomial(g, N),
                "integer_f": is_integer_polynomial(f, N),
                "leftmost_g": coefficient_tuple(g, N),
                "first_f": coefficient_tuple(f, N),
            }
