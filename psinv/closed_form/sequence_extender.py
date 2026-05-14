"""
Extend a discovery's leftmost column by re-running the recursion to a
higher truncation order.

The raw `discoveries.json` records only the first 9 or 11 leading
coefficients of g(z). For algebraic-equation guessing to have enough
constraints, we want 18+ coefficients. When the discovery records the
recursion parameters (b_2, b_4, c_1, c_3, c_5), we can re-execute the
Theorem-4.1 + g_from_f_via_c recursion symbolically and read off as
many coefficients as we want.

Discoveries without recorded parameters cannot be extended this way;
they are returned unchanged.
"""
from __future__ import annotations

import sympy as sp

from psinv.closed_form.algebraic_search import _Timeout, _time_budget
from psinv.representation.free_params import f_from_phi, phi_from_even_params
from psinv.representation.g_recovery import g_from_f_via_c

z = sp.Symbol("z")


def extend_leftmost_column(
    discovery: dict, N: int = 24, seconds: float = 15.0,
) -> list[int] | None:
    """
    Re-derive `discovery["leftmost_g"]` to z-truncation `N` using the
    recorded recursion parameters. Returns the full integer column of
    length N + 1, or None if extension is not possible.
    """
    params = discovery.get("first_witness_params")
    if not isinstance(params, dict):
        return None
    even_params = {2: params.get("b_2", 0), 4: params.get("b_4", 0)}
    odd_c_values = (
        params.get("c_1", 0),
        params.get("c_3", 0),
        params.get("c_5", 0),
    )

    # Graduated extension: try requested N first, fall back through a
    # ladder of smaller truncations. The symbolic recursion's cost
    # roughly quadruples per +2 in N for b_2 != 0 cases, so each step
    # down rescues a significant chunk of the search space at the cost
    # of fewer equations for the downstream algebraic-relation fitter.
    fallback_ladder = [N]
    for smaller in (N - 2, N - 4, N - 6, N - 8, 12, 10):
        if smaller >= 10 and smaller not in fallback_ladder:
            fallback_ladder.append(smaller)

    g = None
    for cur_N in fallback_ladder:
        try:
            with _time_budget(seconds):
                phi = phi_from_even_params(even_params, cur_N)
                f = f_from_phi(phi)
                g = g_from_f_via_c(f, cur_N, odd_c_values=odd_c_values,
                                  verify_consistency=False)
            N = cur_N
            break
        except _Timeout:
            continue
        except Exception:  # noqa: BLE001
            return None
    if g is None:
        return None

    col: list[int] = []
    for k in range(N + 1):
        c = sp.simplify(g.coeff(z, k))
        try:
            col.append(int(c))
        except (TypeError, ValueError):
            return None  # non-integer extension; not a valid discovery
    # Cross-check: the prefix of the extended column must agree with
    # the originally-recorded coefficients.
    original = discovery["leftmost_g"]
    if col[:len(original)] != list(original):
        return None
    return col
