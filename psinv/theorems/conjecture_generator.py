"""
Build a symbolic one-parameter family (g(a, z), f(a, z)) from a cluster.

Given a cluster from `cluster_detector.detect_one_param_clusters`,
substitute a fresh sympy indeterminate `a` for the cluster's varying
parameter axis and re-run the Theorem-4.1 recursion plus
`g_from_f_via_c` exactly as in the original search. The result is a
truncated power series in z whose coefficients are polynomials in a
(and possibly the other fixed parameters).

The resulting (g(a, z), f(a, z)) is, by construction, a Riordan
pseudo-involution mod z^N for *every* substitution of a, because the
recursion satisfies the defining identities at the level of formal
power series in any commutative ring. The verifier confirms this
explicitly.
"""
from __future__ import annotations

import sympy as sp

from psinv.representation.free_params import phi_from_even_params, f_from_phi
from psinv.representation.g_recovery import g_from_f_via_c

z = sp.Symbol("z")


def _split_params(fixed: dict, axis: str, a_sym: sp.Symbol) -> tuple[dict, dict]:
    """
    Build the (even_params, odd_c_values) inputs to the recursion,
    with `axis` replaced by the sympy symbol `a_sym`.
    """
    full = {k: sp.sympify(v) for k, v in fixed.items()}
    full[axis] = a_sym

    even_params = {2: full.get("b_2", 0), 4: full.get("b_4", 0)}
    odd_c_values = (
        full.get("c_1", 0),
        full.get("c_3", 0),
        full.get("c_5", 0),
    )
    return even_params, odd_c_values


def build_symbolic_family(
    cluster: dict,
    N: int = 12,
    a_name: str = "a",
) -> dict:
    """
    Build the symbolic (g(a, z), f(a, z)) for a cluster.

    Parameters
    ----------
    cluster : output of detect_one_param_clusters (single entry)
    N : truncation order for the resulting power series
    a_name : name for the sympy symbol replacing the varying parameter

    Returns
    -------
    dict with:
        - a:                 the sympy Symbol used as the indeterminate
        - phi:               Phi(a, z) = f(a, -z), used by oracle
        - f:                 f(a, z) truncated at degree N
        - g:                 g(a, z) truncated at degree N
        - varying_axis:      str, name of the varying parameter
        - fixed_params:      dict, the four fixed coordinates
        - construction_ok:   True iff the recursion completed without error
        - error:             traceback text if construction_ok is False
    """
    axis = cluster["varying_axis"]
    fixed = cluster["fixed_params"]
    a_sym = sp.Symbol(a_name)
    even_params, odd_c_values = _split_params(fixed, axis, a_sym)

    out: dict = {
        "a": a_sym,
        "varying_axis": axis,
        "fixed_params": fixed,
        "construction_ok": False,
        "error": None,
        "phi": None,
        "f": None,
        "g": None,
    }
    try:
        phi = phi_from_even_params(even_params, N)
        f = f_from_phi(phi)
        g = g_from_f_via_c(f, N, odd_c_values=odd_c_values,
                          verify_consistency=False)
        out.update({
            "phi": sp.expand(phi),
            "f": sp.expand(f),
            "g": sp.expand(g),
            "construction_ok": True,
        })
    except Exception as e:  # noqa: BLE001
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def family_leftmost_column(family: dict, N: int | None = None) -> list[sp.Expr]:
    """
    Return [coeff(g, z^0), ..., coeff(g, z^N)] as sympy expressions in a.
    """
    g = family["g"]
    deg = sp.Poly(g, z).degree() if g.has(z) else 0
    if N is None:
        N = int(deg)
    return [sp.expand(g.coeff(z, k)) for k in range(N + 1)]


def family_f_column(family: dict, N: int | None = None) -> list[sp.Expr]:
    """[coeff(f, z^0), ..., coeff(f, z^N)] as sympy expressions in a."""
    f = family["f"]
    deg = sp.Poly(f, z).degree() if f.has(z) else 0
    if N is None:
        N = int(deg)
    return [sp.expand(f.coeff(z, k)) for k in range(N + 1)]
